# -*- coding: utf-8 -*-
"""
verify_v04_release.py
Comprehensive Verification Suite for XYN Academy SSoT v1.1.0 (Visual Bible v0.4 Golden Master)
Includes verification of the Anti-Flat Shader Upgrade & Hard Negatives across all files.
"""

import os
import glob
import re

bibles_dir = os.path.dirname(os.path.abspath(__file__))
all_bibles_path = os.path.join(bibles_dir, "all_xyn_bibles.md")
v04_path = os.path.join(bibles_dir, "xyn_academy_visual_bible_21_v0.4.md")
readme_path = os.path.join(bibles_dir, "README.md")
gov_path = os.path.join(bibles_dir, "xyn_governance.md")

NEW_SHADER = (
    "masterpiece painterly-cel hybrid anime rendering, rich multi-layered gradient shading, "
    "glossy anisotropic hair highlights with fine loose strands, soft subsurface skin glow, "
    "metallic specular hardware reflections, deep ambient occlusion in intricate fabric folds, "
    "sheer translucent fabric depth, dramatic rim lighting"
)

NEW_HARD_NEGATIVES_SUBSTR = "flat cel shading, flat vector coloring, simple TV anime settei, 1-step shadow, dull matte hair, washed-out colors"

def run_verification():
    print("\n===================================================================")
    print("   RUNNING v1.1.0 (VISUAL v0.4) RELEASE VERIFICATION SUITE         ")
    print("===================================================================\n")
    
    errors = []
    
    # -------------------------------------------------------------
    # 1. Check v0.4 visual bible existence and contents
    # -------------------------------------------------------------
    if not os.path.exists(v04_path) or os.path.getsize(v04_path) < 10000:
        errors.append("xyn_academy_visual_bible_21_v0.4.md missing or too small!")
    else:
        print(f"[PASS] Visual Bible v0.4 exists ({os.path.getsize(v04_path):,} bytes).")
        with open(v04_path, "r", encoding="utf-8") as f:
            v04_c = f.read()
            
        # Check 4 camera presets in v0.4
        cam_presets = [
            "CAM_1_CONCEPT_SHEET_16_9",
            "CAM_2_PORTRAIT_3_4",
            "CAM_3_AVATAR_1_1_FACE_70",
            "CAM_4_PIXEL_HEAD_SPREAD_1_1"
        ]
        for cam in cam_presets:
            if cam not in v04_c:
                errors.append(f"v0.4 missing preset: {cam}")
            else:
                print(f"[PASS] v0.4 contains preset: {cam}")
                
        # Check 3 loadout headers in v0.4
        loadouts = ["LOADOUT_1: CAMPUS_DUTY", "LOADOUT_2: DORM_CASUAL", "LOADOUT_3: FIELD_OPS"]
        for lo in loadouts:
            cnt = v04_c.count(lo)
            if cnt < 22:
                errors.append(f"v0.4 expected >= 22 occurrences of '{lo}', found {cnt}")
            else:
                print(f"[PASS] v0.4 contains {cnt} occurrences of '{lo}'.")
                
        # Check 21 Head & Upper Collar Prompts in v0.4
        huc_count = v04_c.count("Head & Upper Collar Prompt")
        if huc_count < 21:
            errors.append(f"v0.4 expected >= 21 'Head & Upper Collar Prompt', found {huc_count}")
        else:
            print(f"[PASS] v0.4 contains {huc_count} Head & Upper Collar prompts.")
            
        # Check total prompt count in v0.4 (63 loadout prompts: 21 * 3)
        p1_cnt = len(re.findall(r"- \*Prompt:\* `", v04_c))
        if p1_cnt < 63:
            errors.append(f"v0.4 expected >= 63 loadout prompts, found {p1_cnt}")
        else:
            print(f"[PASS] v0.4 contains {p1_cnt} loadout prompts (21 x 3 loadouts).")

        # Check Anti-Flat Shader Upgrade in v0.4
        old_shading_cnt = v04_c.count("luminous multi-layered shading")
        if old_shading_cnt > 0:
            errors.append(f"v0.4 still contains {old_shading_cnt} occurrences of deprecated 'luminous multi-layered shading'!")
        else:
            print("[PASS] v0.4 zero occurrences of deprecated shading.")

        new_shader_cnt = v04_c.count("masterpiece painterly-cel hybrid anime rendering")
        if new_shader_cnt < 4:
            errors.append(f"v0.4 expected >= 4 occurrences of new shader (Universal, CAM_1, CAM_2, CAM_3), found {new_shader_cnt}")
        else:
            print(f"[PASS] v0.4 contains {new_shader_cnt} occurrences of Anti-Flat Shader Upgrade.")

        # Check Anti-Flat Hard Negatives in v0.4
        v04_normalized = re.sub(r'\s+', ' ', v04_c)
        if NEW_HARD_NEGATIVES_SUBSTR not in v04_normalized:
            errors.append("v0.4 missing anti-flat hard negatives in global_hard_negatives!")
        else:
            print("[PASS] v0.4 contains anti-flat hard negatives.")

    # -------------------------------------------------------------
    # 2. Check 21 individual bible files
    # -------------------------------------------------------------
    files = sorted(glob.glob(os.path.join(bibles_dir, "xyn-[0-9][0-9]_*_bible.md")))
    if len(files) != 21:
        errors.append(f"Expected 21 files, found {len(files)}")
    else:
        print(f"[PASS] Found 21 individual character bible files.")
        
    seiyuu_list = []
    
    for f in files:
        fname = os.path.basename(f)
        with open(f, "r", encoding="utf-8") as fp:
            c = fp.read()
            
        # Check system_instructions points to Visual Bible v0.4
        if "Visual Bible v0.4" not in c:
            errors.append(f"{fname}: Missing 'Visual Bible v0.4' reference in system_instructions!")
            
        # Check all 3 loadouts present in Module 5
        m5_m = re.search(r"## MODULE 5:.*?(?=## MODULE 6:)", c, re.DOTALL)
        if not m5_m:
            errors.append(f"{fname}: Missing MODULE 5!")
        else:
            m5_txt = m5_m.group(0)
            for lo in ["LOADOUT_1: CAMPUS_DUTY", "LOADOUT_2: DORM_CASUAL", "LOADOUT_3: FIELD_OPS"]:
                if lo not in m5_txt:
                    errors.append(f"{fname}: Module 5 missing loadout '{lo}'!")
            if "Head & Upper Collar Lock" not in m5_txt:
                errors.append(f"{fname}: Module 5 missing 'Head & Upper Collar Lock'!")
            if "Prompt Loadout 1" not in m5_txt or "Prompt Loadout 2" not in m5_txt or "Prompt Loadout 3" not in m5_txt:
                errors.append(f"{fname}: Module 5 missing one of Prompt Loadout 1/2/3!")

            # Check Anti-Flat Shader Upgrade in Module 5
            if "luminous multi-layered shading" in m5_txt:
                errors.append(f"{fname}: Module 5 still contains deprecated 'luminous multi-layered shading'!")
            if "masterpiece painterly-cel hybrid anime rendering" not in m5_txt:
                errors.append(f"{fname}: Module 5 missing Anti-Flat Shader Upgrade in Art Style & Medium!")

            # Check Anti-Flat Hard Negatives in Module 5
            if NEW_HARD_NEGATIVES_SUBSTR not in m5_txt:
                errors.append(f"{fname}: Module 5 missing anti-flat hard negatives in Hard Negatives line!")
                
        # Check Module 6 has Off-Duty and Field-Ops Visual
        m6_m = re.search(r"## MODULE 6:.*?(?=## MODULE 7:)", c, re.DOTALL)
        if not m6_m:
            errors.append(f"{fname}: Missing MODULE 6!")
        else:
            m6_txt = m6_m.group(0)
            if "- **Off-Duty Visual (Mode Pribadi/Santai):**" not in m6_txt:
                errors.append(f"{fname}: Module 6 missing 'Off-Duty Visual'!")
            if "- **Field-Ops Visual (Mode Lapangan/Insiden):**" not in m6_txt:
                errors.append(f"{fname}: Module 6 missing 'Field-Ops Visual'!")
                
        # Check Module 9 has automatic visual loadout mapping
        m9_m = re.search(r"## MODULE 9:.*?(?=</character_bible>)", c, re.DOTALL)
        if not m9_m:
            errors.append(f"{fname}: Missing MODULE 9!")
        else:
            m9_txt = m9_m.group(0)
            if "Visual Bible v0.4" not in m9_txt:
                errors.append(f"{fname}: Module 9 missing 'Visual Bible v0.4' reference!")
            if "Pemetaan Otomatis Visual Loadout:" not in m9_txt:
                errors.append(f"{fname}: Module 9 missing 'Pemetaan Otomatis Visual Loadout'!")
            # Check 5 points in rubric
            for pt in range(1, 6):
                if f"{pt}." not in m9_txt:
                    errors.append(f"{fname}: Module 9 missing rubric point {pt}!")
                    
        # Check all 9 modules exist in order
        for m_idx in range(1, 10):
            if f"## MODULE {m_idx}:" not in c:
                errors.append(f"{fname}: Missing MODULE {m_idx}!")
                
        # Check Seiyuu
        m_va = re.search(r"- \*\*Voice Actor Reference \(Patokan Tone\):\*\*\s*([^\n]+)", c)
        if m_va:
            seiyuu_list.append((fname, m_va.group(1).strip()))
            
        # Check deprecated tokens
        if "UNTUK PENULISAN NOVEL/NARASI" in c:
            errors.append(f"{fname}: Still contains 'UNTUK PENULISAN NOVEL/NARASI'!")
        if "Pembaca mengira" in c:
            errors.append(f"{fname}: Still contains 'Pembaca mengira'!")
            
    # Check Seiyuu uniqueness
    va_names = [v[1] for v in seiyuu_list]
    if len(set(va_names)) != 21:
        errors.append(f"Seiyuu references not unique! Total: {len(set(va_names))}")
    else:
        print(f"[PASS] All 21 Voice Actor (Seiyuu) references are unique.")
        
    # -------------------------------------------------------------
    # 3. Check all_xyn_bibles.md
    # -------------------------------------------------------------
    with open(all_bibles_path, "r", encoding="utf-8") as fp:
        all_c = fp.read()
        
    if "<!-- XYN ACADEMY CANONICAL SSoT v1.1.0 GOLDEN MASTER (VISUAL v0.4 MULTI-LOADOUT & 4-CAMERA SUITE) -->" not in all_c:
        errors.append("all_xyn_bibles.md missing v1.1.0 Golden Master header!")
    else:
        print("[PASS] all_xyn_bibles.md has correct v1.1.0 Golden Master header.")
        
    cb_count = all_c.count("<character_bible>")
    m5_count = all_c.count("## MODULE 5: VISUAL DNA (Image Generation Blueprint)")
    m9_count = all_c.count("## MODULE 9: AGENT RUNTIME, GOVERNANCE & UPSTREAM SKILL FALLBACK")
    
    if cb_count != 21 or m5_count != 21 or m9_count != 21:
        errors.append(f"all_xyn_bibles.md counts: bibles={cb_count}, M5={m5_count}, M9={m9_count}")
    else:
        print(f"[PASS] all_xyn_bibles.md contains {cb_count} character bibles, {m5_count} M5, and {m9_count} M9 sections.")

    # Check shader and hard negatives in all_xyn_bibles.md
    if all_c.count("masterpiece painterly-cel hybrid anime rendering") != 21:
        errors.append(f"all_xyn_bibles.md expected 21 occurrences of new shader, found {all_c.count('masterpiece painterly-cel hybrid anime rendering')}")
    else:
        print("[PASS] all_xyn_bibles.md contains all 21 Anti-Flat Shaders.")

    if all_c.count(NEW_HARD_NEGATIVES_SUBSTR) != 21:
        errors.append(f"all_xyn_bibles.md expected 21 occurrences of anti-flat hard negatives, found {all_c.count(NEW_HARD_NEGATIVES_SUBSTR)}")
    else:
        print("[PASS] all_xyn_bibles.md contains all 21 Anti-Flat Hard Negatives.")
        
    # Check README and Governance references
    with open(readme_path, "r", encoding="utf-8") as f:
        r_txt = f.read()
    if "xyn_academy_visual_bible_21_v0.4.md" not in r_txt:
        errors.append("README.md does not reference xyn_academy_visual_bible_21_v0.4.md!")
    else:
        print("[PASS] README.md references xyn_academy_visual_bible_21_v0.4.md.")
        
    with open(gov_path, "r", encoding="utf-8") as f:
        g_txt = f.read()
    if "xyn_academy_visual_bible_21_v0.4.md" not in g_txt:
        errors.append("xyn_governance.md does not reference xyn_academy_visual_bible_21_v0.4.md!")
    else:
        print("[PASS] xyn_governance.md references xyn_academy_visual_bible_21_v0.4.md.")
        
    print("\n-------------------------------------------------------------------")
    if errors:
        print(f"VERIFICATION FAILED WITH {len(errors)} ERRORS:")
        for e in errors:
            print(f"  [X] {e}")
        return False
    else:
        print(">>> ALL VERIFICATION CHECKS PASSED (0 ERRORS) <<<")
        print(">>> STATUS: v1.1.0 (VISUAL v0.4) ANTI-FLAT UPGRADE FULLY LOCKED <<<")
        print("-------------------------------------------------------------------\n")
        return True

if __name__ == "__main__":
    success = run_verification()
    if not success:
        exit(1)
