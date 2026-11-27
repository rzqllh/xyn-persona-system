"""Reconcile repository personas with canonical OWNER_CANON_21.json."""
from __future__ import annotations

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
CANON_FILE = ROOT / "XYN_Upgrade_Execution_Pack_v1.0" / "canonical" / "OWNER_CANON_21.json"
PERSONAS_DIR = ROOT / "personas"
REGISTRY_FILE = PERSONAS_DIR / "registry.json"

SLUG_MAP = {
    1: "01_xyn_ritsuka-orchestrator",
    2: "02_xyn_yukari-requirements",
    3: "03_xyn_fuyuka-researcher",
    4: "04_xyn_miori-designer",
    5: "05_xyn_kanade-backend",
    6: "06_xyn_kotone-api",
    7: "07_xyn_hibiki-frontend",
    8: "08_xyn_tamaki-database",
    9: "09_xyn_kotoha-ai",
    10: "10_xyn_ritsuko-devops",
    11: "11_xyn_tsumugi-integrator",
    12: "12_xyn_mayu-debugger",
    13: "13_xyn_rinne-tester",
    14: "14_xyn_reika-auditor",
    15: "15_xyn_sae-security",
    16: "16_xyn_kaname-release",
    17: "17_xyn_fumika-documenter",
    18: "18_xyn_yuzuki-context",
    19: "19_xyn_kiyora-cleanup",
    20: "20_xyn_ayumi-mobile",
    21: "21_xyn_suzune-performance",
}

SHORT_TRIO = {
    1: "Quinella + Lena + Akane",
    2: "Hitagi + Holo + Kaguya",
    3: "Frieren + Echidna + Futaba",
    4: "Kana + Marin + Touko",
    5: "Cardinal + Raphael + Inori",
    6: "Violet + Hayasaka + C.C.",
    7: "Misaka + Nobara + Chisato",
    8: "Mitsuru + Shion + Yuki",
    9: "Kurisu + Kotoko + Rin",
    10: "Asuka + Winry + Kanamori",
    11: "Makoto + Raphtalia + Nezuko",
    12: "Maomao + Naoto + Akane",
    13: "Yumeko + Inca + Kurumi",
    14: "Olivier + Kirigiri + Nao",
    15: "Sinon + Yor + Lucy",
    16: "Integra + Vivy + Saber",
    17: "Elaina + Hori + Megumi",
    18: "Nino + Gaen + Hanekawa",
    19: "Shiki + Ram + Annie",
    20: "Asuna + Kino + Mikasa",
    21: "Maki + Yoruichi + Komugi",
}


def reconcile():
    canon_data = json.loads(CANON_FILE.read_text(encoding="utf-8"))
    canon_by_num = {p["number"]: p for p in canon_data["personas"]}

    registry = json.loads(REGISTRY_FILE.read_text(encoding="utf-8"))
    updated_registry = []

    for reg_item in registry:
        num = int(reg_item["id"].replace("XYN-", ""))
        cp = canon_by_num[num]
        slug = SLUG_MAP[num]
        p_dir = PERSONAS_DIR / slug

        # Update registry item
        reg_item.pop("family", None)
        reg_item["surname"] = None
        reg_item["surname_status"] = "UNIDENTIFIED"
        reg_item["academy_title"] = "XYN"
        reg_item["display_name"] = cp["display_name"]
        reg_item["dna"] = cp["canonical_fusion_trio"]
        reg_item["dorm_locked"] = cp["dorm_locked"]
        reg_item["dorm_candidate"] = cp["dorm_candidate"]
        reg_item["dorm_status"] = cp["dorm_status"]
        updated_registry.append(reg_item)

        # Update PERSONA.json
        meta_file = p_dir / "PERSONA.json"
        if meta_file.is_file():
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
            meta.pop("family", None)
            meta["surname"] = None
            meta["surname_status"] = "UNIDENTIFIED"
            meta["academy_title"] = "XYN"
            meta["display_name"] = cp["display_name"]
            meta["dna"] = cp["canonical_fusion_trio"]
            meta["dorm_locked"] = cp["dorm_locked"]
            meta["dorm_candidate"] = cp["dorm_candidate"]
            meta["dorm_status"] = cp["dorm_status"]
            meta_file.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        # Update SOUL.md
        soul_file = p_dir / "SOUL.md"
        if soul_file.is_file():
            soul_text = soul_file.read_text(encoding="utf-8")
            # Update title line
            if num == 1:
                soul_text = re.sub(r"^#\s+.*", '# Ritsuka ("Quinella" in owner-facing chat) — SOUL v2.0.0-rc1', soul_text, count=1)
            else:
                soul_text = re.sub(r"^#\s+.*", f'# {cp["display_name"]} — SOUL v2.0.0-rc1', soul_text, count=1)

            # Update Three balanced influences bullet points for specialists (2-21)
            if num > 1:
                trio = cp["canonical_fusion_trio"]
                # Match the bullet block
                bullet_pattern = r"(## Three balanced influences[^\n]*\n)(-\s*\*\*[^*]+\*\*[^\n]*\n)(-\s*\*\*[^*]+\*\*[^\n]*\n)(-\s*\*\*[^*]+\*\*[^\n]*\n)"
                m = re.search(bullet_pattern, soul_text)
                if m:
                    # extract old explanations
                    def get_desc(line):
                        parts = line.split(":", 1)
                        return parts[1].strip() if len(parts) > 1 else ""

                    d1 = get_desc(m.group(2))
                    d2 = get_desc(m.group(3))
                    d3 = get_desc(m.group(4))

                    new_bullets = (
                        f"{m.group(1)}"
                        f"- **{trio[0]}**: {d1}\n"
                        f"- **{trio[1]}**: {d2}\n"
                        f"- **{trio[2]}**: {d3}\n"
                    )
                    soul_text = soul_text[:m.start()] + new_bullets + soul_text[m.end():]

            soul_file.write_text(soul_text, encoding="utf-8", newline="\n")

        # Update STYLE.md
        style_file = p_dir / "STYLE.md"
        if style_file.is_file():
            style_text = style_file.read_text(encoding="utf-8")
            strio = SHORT_TRIO[num]
            # Update Archetype line e.g. - **Archetype:** ... (...)
            style_text = re.sub(
                r"(\*\*Archetype:\*\*\s*[^(]+\()[^)]+(\))",
                rf"\g<1>{strio}\g<2>",
                style_text,
                count=1,
            )
            style_file.write_text(style_text, encoding="utf-8", newline="\n")

    REGISTRY_FILE.write_text(json.dumps(updated_registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Reconciled 21 personas against {CANON_FILE.name}")


if __name__ == "__main__":
    reconcile()
