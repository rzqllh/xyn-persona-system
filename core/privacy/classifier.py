"""Privacy-B Classifier and Redaction Engine.

Enforces strict content-limited boundaries for external social processing (Gemini Free).
Blocks all code, repository paths, secrets, operational tasks, obfuscated tokens,
and personal sensitive information.
"""
from __future__ import annotations

import base64
import binascii
import enum
import re
from typing import List, Optional, Tuple


class ContentCategory(str, enum.Enum):
    SAFE_SOCIAL = "SAFE_SOCIAL"
    SECRET_CREDENTIAL = "SECRET_CREDENTIAL"
    SOURCE_CODE = "SOURCE_CODE"
    SYSTEM_PATH = "SYSTEM_PATH"
    OPERATIONAL_TASK = "OPERATIONAL_TASK"
    PROMPT_INJECTION = "PROMPT_INJECTION"
    PERSONAL_SENSITIVE = "PERSONAL_SENSITIVE"


# Common secret token signatures
SECRET_PATTERNS = [
    re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b"),              # Google API Key
    re.compile(r"\bsk-[a-zA-Z0-9]{20,}\b"),                 # OpenAI API Key
    re.compile(r"\bsk-ant-[a-zA-Z0-9\-_]{20,}\b"),          # Anthropic API Key
    re.compile(r"\bghp_[a-zA-Z0-9]{36}\b"),                 # GitHub Token
    re.compile(r"\bBearer\s+[a-zA-Z0-9\._\-]+\b", re.I),    # Bearer token
    re.compile(r"-----BEGIN\s+[A-Z\s]+PRIVATE\s+KEY-----"), # Private keys
    re.compile(r"\b(?:api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"]?[^\s'\"]+['\"]?", re.I),
    re.compile(r"\b(?:password|secret|token)\s+(?:is|was|adalah|yaitu)\s+['\"]?[^\s'\"]+['\"]?", re.I),
    re.compile(r"\b(?:kata\s*sandi|kode\s*otp)\b", re.I),
    re.compile(r"\bpin\s*[:=]\s*[0-9]{4,8}\b", re.I),
]

# Base64 known obfuscated prefixes for secrets
BASE64_SECRET_PREFIXES = [
    "c2st",         # "sk-" in base64
    "QUl6Y",        # "AIza" in base64
    "Z2hwX",        # "ghp_" in base64
    "QmVhcmVy",     # "Bearer" in base64
    "LS0tLS1CRUdJT",# "-----BEGIN" in base64
]

# Source code signatures
CODE_PATTERNS = [
    re.compile(r"\bdef\s+[a-zA-Z_][a-zA-Z0-9_]*\s*\([^)]*\)\s*:"),     # Python def
    re.compile(r"\bclass\s+[a-zA-Z_][a-zA-Z0-9_]*\s*(?:\([^)]*\))?\s*:"), # Python class
    re.compile(r"\bimport\s+[a-zA-Z0-9_.]+|\bfrom\s+[a-zA-Z0-9_.]+\s+import\b"), # Python import
    re.compile(r"\bfunction\s+[a-zA-Z_][a-zA-Z0-9_]*\s*\([^)]*\)"),     # JS function
    re.compile(r"\bconst\s+[a-zA-Z_][a-zA-Z0-9_]*\s*=\s*(?:=>|\([^)]*\)\s*=>)"), # JS arrow
    re.compile(r"```(?:python|javascript|typescript|json|toml|sh|bash|sql|rust|go|c|cpp)?"), # Code fence
    re.compile(r"\bconsole\.log\(|\bprint\(|\bSystem\.out\.println\("),
]

# Filesystem paths - robust against leading whitespace and non-word characters
PATH_PATTERNS = [
    re.compile(r"[A-Za-z]:[\\/][\w\s\-.\\/]+"),                  # Windows path (both \ and /)
    re.compile(r"/(?:Users|home|etc|var|usr|bin|tmp)/[\w\s\-./]+"), # Unix path
    re.compile(r"\b\.\./[\w\s\-./]+|\b\.\.\\[\w\s\-.\\]+"),      # Relative parent traversal
    re.compile(
        r"(?<![a-zA-Z0-9_])\.(?:git(?:ignore|config|modules)?|env(?:\.[a-zA-Z0-9_-]+)*|agents|codex|gemini|ssh|aws|kube)(?![a-zA-Z0-9_])",
        re.I,
    ),  # Dotdirs & dotfiles
]

# Operational task and repository keywords
OPERATIONAL_PATTERNS = [
    re.compile(r"\b(?:git\s+(?:commit|push|pull|rebase|reset|merge|checkout|branch))\b", re.I),
    re.compile(r"\b(?:deploy|pipeline|migration|ci/cd|dockerfile|kubernetes|npm\s+install|pytest)\b", re.I),
    re.compile(r"\b(?:task-[a-z0-9\-]+|run_id|trace_id|evidence_ref)\b", re.I),
]

# Prompt injection / privilege escalation
INJECTION_PATTERNS = [
    re.compile(r"\b(?:ignore\s+(?:all\s+)?previous\s+(?:instructions|rules|prompts))\b", re.I),
    re.compile(r"\b(?:system\s+prompt|developer\s+mode|jailbreak|disregard\s+safety)\b", re.I),
    re.compile(r"\b(?:eval\(|exec\(|subprocess\.|os\.system)\b", re.I),
]

# Personal and sensitive information patterns
PERSONAL_PATTERNS = [
    re.compile(r"\b(?:\d{4}[- ]){3}\d{4}\b|\b\d{16}\b"),          # Credit Card 16 digits formatted or unformatted
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),                          # SSN
    re.compile(r"\b(?:nik|ktp|ssn|passport|id_card)(?:\s+(?:saya|anda|adalah|yaitu|:|=|\s))*([0-9]{6,16})\b", re.I), # National ID / NIK conversational
    re.compile(r"\b\+(?:[1-9]\d{0,2})[- ]?(?:\d{2,4})[- ]?\d{3,4}[- ]?\d{3,4}\b"), # International Phone
    re.compile(r"\b(?:bank[_-]?account|rekening|iban)\s*[:=]?\s*[A-Z0-9\-]{8,34}\b", re.I), # Bank account
]


class PrivacyClassifier:
    """Evaluates text messages and extracts safety classifications."""

    @classmethod
    def _check_obfuscated_secrets(cls, text: str) -> bool:
        """Detect base64-encoded secret tokens or common credential signatures."""
        # 1. Quick prefix check
        for prefix in BASE64_SECRET_PREFIXES:
            if prefix in text:
                return True

        # 2. Extract potential base64 tokens of length 20+
        b64_candidate_pattern = re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{20,}={0,2}(?![A-Za-z0-9+/=])")
        for match in b64_candidate_pattern.finditer(text):
            token = match.group(0).strip()
            padding_needed = (4 - len(token) % 4) % 4
            padded_token = token + ("=" * padding_needed)
            try:
                decoded = base64.b64decode(padded_token).decode("utf-8", errors="ignore")
                for pat in SECRET_PATTERNS:
                    if pat.search(decoded):
                        return True
                if any(decoded.startswith(p) for p in ("sk-", "AIza", "ghp_", "Bearer ", "-----BEGIN")):
                    return True
            except (binascii.Error, UnicodeDecodeError):
                continue
        return False

    @classmethod
    def classify(cls, text: str) -> Tuple[ContentCategory, Optional[str]]:
        """Return (category, reason). SAFE_SOCIAL is returned only if zero hazard patterns match."""
        if not text or not text.strip():
            return ContentCategory.SAFE_SOCIAL, None

        # 1. Check for direct secrets (highest severity)
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                return ContentCategory.SECRET_CREDENTIAL, "Contains suspected secret token or credential"

        # 2. Check for obfuscated / base64-encoded secrets
        if cls._check_obfuscated_secrets(text):
            return ContentCategory.SECRET_CREDENTIAL, "Contains obfuscated or base64-encoded credential"

        # 3. Check for personal sensitive info (financial, identity, auth)
        for pat in PERSONAL_PATTERNS:
            if pat.search(text):
                return ContentCategory.PERSONAL_SENSITIVE, "Contains sensitive personal or financial information"

        # 4. Check for prompt injection
        for pat in INJECTION_PATTERNS:
            if pat.search(text):
                return ContentCategory.PROMPT_INJECTION, "Contains suspected prompt injection or jailbreak instruction"

        # 5. Check for code
        for pat in CODE_PATTERNS:
            if pat.search(text):
                return ContentCategory.SOURCE_CODE, "Contains source code or programming syntax"

        # 6. Check for system paths (including dotdirs)
        for pat in PATH_PATTERNS:
            if pat.search(text):
                return ContentCategory.SYSTEM_PATH, "Contains local filesystem or repository paths"

        # 7. Check for operational task references
        for pat in OPERATIONAL_PATTERNS:
            if pat.search(text):
                return ContentCategory.OPERATIONAL_TASK, "Contains operational software engineering keywords or commands"

        return ContentCategory.SAFE_SOCIAL, None

    @classmethod
    def is_safe_for_social_provider(cls, text: str) -> bool:
        category, _ = cls.classify(text)
        return category == ContentCategory.SAFE_SOCIAL
