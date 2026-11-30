"""Rank local design references and assemble a design-system draft as JSON."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().with_name("data")
STOP_WORDS = {"a", "an", "and", "for", "in", "of", "the", "to", "with"}
TEXT_PAIRS = (
    ("On Primary", "Primary"), ("On Secondary", "Secondary"), ("On Accent", "Accent"),
    ("Foreground", "Background"), ("Card Foreground", "Card"),
    ("Muted Foreground", "Muted"), ("On Destructive", "Destructive"),
)
CONDITIONS = (
    "content-focused", "conversion-focused", "dashboard", "data-heavy",
    "low-performance", "mobile", "trust-needed", "ux-focused",
)
CONTEXT_RULE_KEYS = {
    condition: f"if_{condition.replace('-', '_')}" for condition in CONDITIONS
}
RULE_KEYS = {"must_have", *CONTEXT_RULE_KEYS.values()} | {
    "if_booking", "if_boutique", "if_casual", "if_checkout", "if_children",
    "if_collaboration", "if_competitive", "if_creative_field", "if_crop_focused",
    "if_delivery", "if_discovery_focused", "if_engagement_metric",
    "if_experience_focused", "if_gamification", "if_health", "if_hero_needed",
    "if_large_dataset", "if_light_mode_needed", "if_luxury", "if_medication",
    "if_meditation", "if_minimal_portfolio", "if_personalized", "if_pre_launch",
    "if_salary_focused", "if_team_collaboration", "if_video_ready",
}
RULE_ACTION_PATTERNS = {
    "style": r"[a-z0-9]+(?:-[a-z0-9]+)*",
    "constraint": r"[a-z0-9]+(?:-[a-z0-9]+)*",
    "pattern": r"[^:\r\n]+",
    "mode": r"dark|light",
}
DOMAINS = {
    "products": ("Product Type", "Keywords"),
    "styles": ("Style Category", "Aliases", "Keywords", "Best For"),
    "typography": ("Font Pairing Name", "Mood/Style Keywords", "Best For"),
}


def rows(name: str) -> list[dict[str, str]]:
    with (DATA / f"{name}.csv").open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames is not None and len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"Duplicate column header in {name}.csv")
        result = list(reader)
    if not result or any(None in row or None in row.values() for row in result):
        raise ValueError(f"Invalid design data in {name}.csv")
    return result


def words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.casefold())


def rank(
    entries: list[dict[str, str]], fields: tuple[str, ...], query: str,
) -> list[dict[str, str]]:
    """Use BM25 for discoverability and prefer an exact normalized row title."""
    query_words = words(query)
    terms = set(query_words) - STOP_WORDS
    if not terms or not entries:
        return []
    texts = [[word for field in fields for word in words(row[field])] for row in entries]
    average = sum(map(len, texts)) / len(texts) or 1
    frequencies = Counter(term for document in texts for term in set(document) & terms)
    scored = []
    for row, document in zip(entries, texts):
        counts = Counter(document)
        overlap = terms & counts.keys()
        if not overlap:
            continue
        normalizer = 1.5 * (0.25 + 0.75 * len(document) / average)
        score = sum(
            math.log1p((len(entries) - frequencies[term] + 0.5) / (frequencies[term] + 0.5))
            * 2.5 * counts[term] / (counts[term] + normalizer)
            for term in sorted(overlap)
        )
        title = row[fields[0]]
        scored.append((words(title) != query_words, -score, title.casefold(), row))
    return [item[-1] for item in sorted(scored, key=lambda item: item[:3])]


def source(file: str, field: str, row: dict[str, str]) -> dict[str, str]:
    return {"file": f"data/{file}.csv", "field": field, "value": row[field]}


def search(domain: str, query: str, limit: int) -> list[dict]:
    fields = DOMAINS[domain]
    entries = rows(domain)
    if domain == "styles":
        entries = [row for row in entries if row["Status"] != "deprecated"]
    return [
        {
            "name": row[fields[0]],
            "summary": row[fields[-1]],
            "source": source(domain, fields[0], row),
        }
        for row in rank(entries, fields, query)[:limit]
    ]


def join(entries: list[dict[str, str]], field: str, key: str) -> dict[str, str]:
    matches = [row for row in entries if row[field] == key]
    if len(matches) != 1:
        raise ValueError(f"Expected one row for {field} {key!r}, found {len(matches)}")
    return matches[0]


def luminance(color: str) -> float:
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError(f"Invalid semantic color {color!r}")
    rgb = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in rgb]
    return sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear))


def assess_text_pairs(palette: dict[str, str]) -> list[dict]:
    assessments = []
    for foreground, background in TEXT_PAIRS:
        high, low = sorted((luminance(palette[foreground]), luminance(palette[background])), reverse=True)
        ratio = (high + 0.05) / (low + 0.05)
        assessments.append({
            "foreground": {"role": foreground, "value": palette[foreground]},
            "background": {"role": background, "value": palette[background]},
            "contrast": round(ratio, 3),
            "normal_text_aa": "pass" if ratio >= 4.5 else "revise",
        })
    return assessments


def reject_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate decision rule key {key!r}")
        result[key] = value
    return result


def guidance(
    reasoning: dict[str, str], conditions: list[str], active_styles: set[str],
) -> tuple[list[str], list[str]]:
    rules = json.loads(reasoning["Decision_Rules"], object_pairs_hook=reject_duplicate_json_keys)
    if not isinstance(rules, dict):
        raise ValueError("Expected a JSON object for decision rules")

    parsed = {}
    for field, items in rules.items():
        if field not in RULE_KEYS:
            raise ValueError(f"Unknown decision rule key {field!r}")
        if not isinstance(items, list):
            raise ValueError(f"Expected decision rule actions in a list for {field!r}")
        actions = []
        for action in items:
            if not isinstance(action, str):
                raise ValueError(f"Expected a decision rule action string for {field!r}")
            kind, _, value = action.partition(":")
            pattern = RULE_ACTION_PATTERNS.get(kind)
            if pattern is None:
                raise ValueError(f"Unknown decision rule action {kind!r} for {field!r}")
            if not value.strip() or not re.fullmatch(pattern, value):
                raise ValueError(f"Invalid {kind} decision rule value {value!r} for {field!r}")
            if kind == "style" and value not in active_styles:
                raise ValueError(f"Unknown or inactive decision rule style {value!r} for {field!r}")
            actions.append((kind, value))
        parsed[field] = actions

    selected = [
        (kind, value)
        for field in ("must_have", *(CONTEXT_RULE_KEYS[condition] for condition in conditions))
        for kind, value in parsed.get(field, [])
    ]
    style_ids = list(dict.fromkeys(value for kind, value in selected if kind == "style"))
    constraints = list(dict.fromkeys(value for kind, value in selected if kind == "constraint"))
    return style_ids, constraints


def style_option(row: dict[str, str]) -> dict:
    return {
        "name": row["Style Category"],
        "good_for": row["Best For"],
        "avoid_for": row["Do Not Use For"],
        "upstream_cost": row["Performance"],
        "upstream_accessibility_label": row["Accessibility"],
        "rtl": row["rtl_level"],
        "source": source("styles", "Style ID", row),
    }


def type_option(row: dict[str, str]) -> dict:
    heading, _, body = row["Category"].partition("+")
    system_families = {
        "serif": "Georgia, serif",
        "mono": "ui-monospace, monospace",
    }
    return {
        "name": row["Font Pairing Name"],
        "heading_candidate": row["Heading Font"],
        "body_candidate": row["Body Font"],
        "heading_fallback": system_families.get(heading.strip().casefold(), "system-ui, sans-serif"),
        "body_fallback": system_families.get(body.strip().casefold(), "system-ui, sans-serif"),
        "source": source("typography", "Font Pairing Name", row),
    }


def draft(query: str, conditions: list[str]) -> dict:
    matches = rank(rows("products"), DOMAINS["products"], query)
    if not matches:
        return {"query": query, "status": "no_match"}
    product = matches[0]
    category = product["Product Type"]
    palette = join(rows("colors"), "Product Type", category)
    reasoning = join(rows("ui-reasoning"), "UI_Category", category)
    styles = [row for row in rows("styles") if row["Status"] == "active"]
    style_ids, constraints = guidance(reasoning, conditions, {row["Style ID"] for row in styles})
    style_brief = (
        f"{product['Primary Style Recommendation']} {product['Secondary Styles']} {category}"
    )
    candidates = rank(styles, DOMAINS["styles"], style_brief)
    selected_styles = [row for row in styles if row["Style ID"] in style_ids]
    selected_styles += [row for row in candidates if row not in selected_styles]
    typography = rank(rows("typography"), DOMAINS["typography"], f"{reasoning['Typography_Mood']} {category}")
    pairs = assess_text_pairs(palette)
    return {
        "query": query,
        "status": "draft",
        "product": category,
        "match": "exact" if words(category) == words(query) else "ranked",
        "other_categories": [row["Product Type"] for row in matches[1:4]],
        "conditions": list(dict.fromkeys(conditions)),
        "layout_candidate": reasoning["Recommended_Pattern"] or product["Landing Page Pattern"],
        "product_considerations": product["Key Considerations"],
        "dashboard_candidate": product["Dashboard Style (if applicable)"],
        "rtl": product["rtl_level"],
        "style_candidates": [style_option(row) for row in selected_styles[:3]],
        "typography_candidates": [type_option(row) for row in typography[:2]],
        "color_seed": [item for item in pairs if item["normal_text_aa"] == "pass"],
        "revise_color_pairs": [item for item in pairs if item["normal_text_aa"] == "revise"],
        "unchecked_visual_tokens": {role: palette[role] for role in ("Border", "Ring")},
        "motion_ideas": reasoning["Key_Effects"],
        "review_prompts": {"constraints_to_assess": constraints, "anti_patterns": reasoning["Anti_Patterns"]},
        "sources": [
            source("products", "Product Type", product),
            source("colors", "Product Type", palette),
            source("ui-reasoning", "UI_Category", reasoning),
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    finder = subcommands.add_parser("search", help="Find product, visual style or typography references")
    finder.add_argument("domain", choices=DOMAINS)
    finder.add_argument("query")
    finder.add_argument("--limit", type=int, choices=range(1, 11), default=5, metavar="1-10")
    builder = subcommands.add_parser("draft", help="Join local design data and assess semantic color pairs")
    builder.add_argument("query")
    builder.add_argument("--context", choices=CONDITIONS, action="append", default=[])
    options = parser.parse_args()
    query = options.query.strip()
    if not (set(words(query)) - STOP_WORDS) or len(query) > 300:
        parser.error("query must contain a search term and fit within 300 characters")
    try:
        if options.command == "search":
            results = search(options.domain, query, options.limit)
            data = {"query": query, "status": "results" if results else "no_match", "results": results}
        else:
            data = draft(query, options.context)
    except (OSError, UnicodeError, csv.Error, KeyError, ValueError) as exc:
        parser.exit(2, f"Cannot use local design data: {exc}\n")
    print(json.dumps(data, indent=2, ensure_ascii=True))
    return 1 if data["status"] == "no_match" else 0


if __name__ == "__main__":
    raise SystemExit(main())
