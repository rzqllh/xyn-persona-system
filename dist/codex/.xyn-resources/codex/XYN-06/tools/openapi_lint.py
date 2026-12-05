#!/usr/bin/env python3
"""Structural linter for OpenAPI 3.x JSON contract documents.

Reads one OpenAPI 3.x document as JSON and reports structural contract
defects: missing/duplicate operationId, undeclared or non-required path
parameters, operations without a 4xx/default error response, error
responses that do not use the shared error schema, mutating operations that
declare x-requires-idempotency but omit the idempotency header, nullable
without a sibling type, $ref to a missing component, and shared error schemas
missing code/message.

JSON only. This tool deliberately does not parse YAML, because the Python
standard library has no YAML parser and this kit forbids third-party
dependencies. Convert YAML specs to JSON before running (for example with the
project's existing tooling) or report TOOL_UNAVAILABLE.

Exit codes: 0 = no errors, 1 = errors found, 2 = unreadable or unparsable input.

Structural only: a clean run never proves correctness, auth, semantics or
runtime behavior. It is not a replacement for Spectral, a contract test or Rinne's review.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
MUTATING = ("post", "put", "patch", "delete")
DEFAULT_IDEMPOTENCY_HEADER = "Idempotency-Key"
REQUIRED_ERROR_FIELDS = ("code", "message")
PATH_PARAM = re.compile(r"\{([^{}]+)\}")


def is_error_response(status: str) -> bool:
    return status == "default" or (len(status) == 3 and status.isdigit() and status.startswith("4"))


def resolve_pointer(ref: str, root: dict) -> bool:
    """Return True when a local JSON pointer $ref resolves inside the document."""
    if not ref.startswith("#/"):
        return True  # external references are out of scope, not an error here
    node = root
    for raw in ref[2:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict) and token in node:
            node = node[token]
        elif isinstance(node, list) and token.isdigit() and int(token) < len(node):
            node = node[int(token)]
        else:
            return False
    return True


def schema_ref(schema: object) -> str | None:
    if isinstance(schema, dict):
        ref = schema.get("$ref")
        if isinstance(ref, str):
            return ref
    return None


def response_schema(response: object) -> object:
    if not isinstance(response, dict):
        return None
    content = response.get("content")
    if not isinstance(content, dict):
        return None
    for media in content.values():
        if isinstance(media, dict) and "schema" in media:
            return media["schema"]
    return None


def collect_refs(node: object, out: list[str]) -> None:
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str):
            out.append(ref)
        for value in node.values():
            collect_refs(value, out)
    elif isinstance(node, list):
        for value in node:
            collect_refs(value, out)


def scan_schemas(schemas: object, findings: list[dict], where: str) -> None:
    """Walk every schema object under components.schemas and flag nullable without type."""
    if not isinstance(schemas, dict):
        return
    skip_keys = {"example", "examples", "enum", "default", "const", "required"}
    for name, schema in schemas.items():
        stack = [(schema, f"{where}/{name}")]
        while stack:
            node, path = stack.pop()
            if not isinstance(node, dict):
                continue
            if (
                node.get("nullable") is True
                and "type" not in node
                and "$ref" not in node
                and not any(key in node for key in ("oneOf", "anyOf", "allOf"))
            ):
                findings.append({
                    "rule": "NULLABLE-001",
                    "severity": "error",
                    "where": path,
                    "message": "nullable: true without a sibling type makes the schema ambiguous",
                })
            for key, value in node.items():
                if key in skip_keys:
                    continue
                if isinstance(value, dict):
                    stack.append((value, f"{path}/{key}"))
                elif isinstance(value, list):
                    for index, sub in enumerate(value):
                        if isinstance(sub, (dict, list)):
                            stack.append((sub, f"{path}/{key}/{index}"))

def lint(document: object) -> list[dict]:
    findings: list[dict] = []

    def add(rule: str, where: str, message: str, severity: str = "error") -> None:
        findings.append({"rule": rule, "severity": severity, "where": where, "message": message})

    if not isinstance(document, dict):
        add("DOC-001", "document", "root must be a JSON object")
        return findings

    version = document.get("openapi")
    if not isinstance(version, str) or not version.startswith("3."):
        add("DOC-001", "openapi", "missing or non-3.x 'openapi' version field")

    paths = document.get("paths")
    if not isinstance(paths, dict) or not paths:
        add("DOC-002", "paths", "document declares no paths")
        paths = {}

    schemas = (document.get("components") or {}).get("schemas") if isinstance(document.get("components"), dict) else None
    shared_error_refs = set()
    if isinstance(schemas, dict):
        for name, schema in schemas.items():
            ref = f"#/components/schemas/{name}"
            if isinstance(schema, dict) and schema.get("type") == "object":
                props = schema.get("properties") or {}
                if isinstance(props, dict) and all(field in props for field in REQUIRED_ERROR_FIELDS):
                    shared_error_refs.add(ref)
                    required = schema.get("required") or []
                    for field in REQUIRED_ERROR_FIELDS:
                        if isinstance(required, list) and field not in required:
                            add("ERR-003", ref, f"shared error schema does not require '{field}'")
    if not shared_error_refs:
        add("ERR-003", "components.schemas", "no shared error schema object with 'code' and 'message' properties")

    operation_ids: dict[str, str] = {}
    seen_paths: set[str] = set()

    for path, path_item in paths.items():
        if path == "$ref" or str(path).startswith("x-"):
            continue  # path-level extensions and reference fields are not operations
        if not isinstance(path_item, dict):
            add("PATH-001", path, "path item is not an object")
            continue
        normalized = re.sub(r"\{[^{}]+\}", "{}", path)
        if normalized in seen_paths:
            add("PATH-004", path, "path is ambiguous with another path that has the same shape")
        seen_paths.add(normalized)

        shared_params = path_item.get("parameters") if isinstance(path_item.get("parameters"), list) else []
        declared_path_params = {}
        for index, param in enumerate(shared_params):
            if isinstance(param, dict) and param.get("in") == "path":
                declared_path_params[param.get("name")] = (param, f"path-level parameters/{index}")

        for method in METHODS:
            operation = path_item.get(method)
            if operation is None:
                continue
            where = f"{method.upper()} {path}"
            if not isinstance(operation, dict):
                add("OP-001", where, "operation is not an object")
                continue
            if not path_item.get("parameters"):
                declared_path_params = {}
            op_params = operation.get("parameters") if isinstance(operation.get("parameters"), list) else []
            for index, param in enumerate(op_params):
                if isinstance(param, dict) and param.get("in") == "path":
                    declared_path_params[param.get("name")] = (param, f"{where} parameters/{index}")

            op_id = operation.get("operationId")
            if not isinstance(op_id, str) or not op_id.strip():
                add("OP-002", where, "missing operationId")
            elif op_id in operation_ids:
                add("OP-003", where, f"duplicate operationId '{op_id}' (also {operation_ids[op_id]})")
            else:
                operation_ids[op_id] = where

            for template_param in PATH_PARAM.findall(path):
                entry = declared_path_params.get(template_param)
                if entry is None:
                    add("PARAM-001", where, f"path parameter '{{{template_param}}}' is not declared in the operation")
                    continue
                param, param_where = entry
                if param.get("required") is not True:
                    add("PARAM-002", param_where, f"path parameter '{template_param}' must set required: true")

            responses = operation.get("responses")
            if not isinstance(responses, dict) or not responses:
                add("RESP-001", where, "operation declares no responses")
                continue
            error_keys = [status for status in responses if is_error_response(str(status))]
            has_default = any(str(status) == "default" for status in responses)
            if not has_default and not any(re.fullmatch(r"4\d\d", str(status)) for status in error_keys):
                add("RESP-002", where, "no 4xx or default error response declared")

            for status in error_keys:
                schema = response_schema(responses.get(status))
                ref = schema_ref(schema)
                if schema is None:
                    add("RESP-003", where, f"error response '{status}' has no schema")
                    continue
                if ref is None or ref not in shared_error_refs:
                    add("ERR-001", where, f"error response '{status}' does not reference the shared error schema")

            if method in MUTATING and operation.get("x-requires-idempotency") is True:
                header = operation.get("x-idempotency-header", DEFAULT_IDEMPOTENCY_HEADER)
                header_names = {
                    (param.get("name") or "").lower()
                    for param in op_params
                    if isinstance(param, dict) and param.get("in") == "header"
                }
                for param in shared_params:
                    if isinstance(param, dict) and param.get("in") == "header":
                        header_names.add((param.get("name") or "").lower())
                if str(header).lower() not in header_names:
                    add("IDEM-001", where, f"x-requires-idempotency set but header '{header}' is not declared")

    refs: list[str] = []
    collect_refs(document, refs)
    for ref in refs:
        if not resolve_pointer(ref, document):
            add("REF-001", ref, "$ref points to a missing component")

    scan_schemas(schemas, findings, "#/components/schemas")
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Structural linter for OpenAPI 3.x JSON documents.")
    parser.add_argument("path", help="OpenAPI JSON document to lint")
    parser.add_argument("--json", action="store_true", help="emit machine-readable findings")
    args = parser.parse_args(argv)
    try:
        with open(args.path, "r", encoding="utf-8-sig") as handle:
            document = json.load(handle)
    except OSError as exc:
        print(f"openapi_lint: cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        if args.path.lower().endswith((".yaml", ".yml")):
            print(
                f"openapi_lint: {args.path} is not JSON; this tool cannot parse YAML without a dependency. "
                "Convert to JSON and retry.",
                file=sys.stderr,
            )
        else:
            print(f"openapi_lint: invalid JSON in {args.path}: {exc}", file=sys.stderr)
        return 2

    findings = lint(document)
    errors = sum(1 for item in findings if item["severity"] == "error")
    warnings = len(findings) - errors
    version = document.get("openapi") if isinstance(document, dict) else None
    if args.json:
        print(json.dumps(
            {"path": args.path, "openapi": version, "errors": errors, "warnings": warnings, "findings": findings},
            indent=2,
        ))
    else:
        for item in findings:
            print(f"{item['severity'].upper():7} {item['rule']}  {item['where']}: {item['message']}")
        status = "PASS" if errors == 0 else "FAIL"
        print(f"{status}: {errors} error(s), {warnings} warning(s) in {args.path}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())