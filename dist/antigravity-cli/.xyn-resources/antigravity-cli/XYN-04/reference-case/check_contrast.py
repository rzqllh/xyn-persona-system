"""Check the documented text pairs in DESIGN.md with the WCAG relative-luminance formula."""
from __future__ import annotations

import re
import sys
from pathlib import Path

def luminance(color: str) -> float:
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear))


def contrast(first: str, second: str) -> float:
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def read_tokens(path: Path) -> dict[str, str]:
    source = path.read_text(encoding="utf-8")
    tokens = {}
    for name, raw in re.findall(r"--([a-z-]+):\s*(#[0-9a-fA-F]{6})", source):
        tokens[name] = raw.lower()
    return tokens


def main() -> int:
    if len(sys.argv) > 2:
        print("usage: python check_contrast.py [page.html]", file=sys.stderr)
        return 2
    page = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("after.html")
    try:
        tokens = read_tokens(page)
    except (OSError, UnicodeError) as exc:
        print(f"Cannot read {page}: {exc}", file=sys.stderr)
        return 2
    pairs = (("text", "canvas", 4.5), ("muted", "canvas", 4.5), ("on-action", "accent", 4.5))
    failed = False
    for foreground, background, minimum in pairs:
        if foreground not in tokens or background not in tokens:
            print(f"MISSING {foreground}/{background}")
            failed = True
            continue
        value = contrast(tokens[foreground], tokens[background])
        passed = value >= minimum
        failed |= not passed
        print(f"{'PASS' if passed else 'FAIL'} {foreground}/{background}: {value:.2f}:1 (minimum {minimum}:1)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
