# XYN Portable v3 · Current Handoff

**Branch aktif:** `main` (`origin`: `https://github.com/rzqllh/xyn-persona-system.git`).
**Status rilis:** `release_authorized: true` (`OWNER-VERIFIED`, Track 1, Track 2, dan Track 3 100% `PASS`).

---

## Status 3 Track Utama (`2026-12-07`)

- **Track 1 — Local Harness Sync & User-Scope `doctor` Cleanliness (`PASS`):**
  - Hard-guard 11 `PROTECTED_USER_FILES` (`auth.json`, `config.toml`, `settings.json`, `.env`, `.env.local`, `config.yaml`, `oauth_creds.json`, `google_accounts.json`, `jetski-standalone-oauth-token`, `credentials.json`, `.credentials.json`) di [cli/install.mjs](../../cli/install.mjs) dan [xyn/cli.py](../../xyn/cli.py).
  - Isolasi user-scope `codex` skills ke `~/.codex/skills/` (terpisah dari `antigravity-cli` di `~/.agents/skills/`) serta migrasi otomatis ledger lama `PROTECTED_USER_FILES` ke sibling `*.xyn-example.*`.
  - `node bin/xyn.mjs doctor --scope user` keluar dengan kode `0` (`integrity OK`, `glossaryMatch=true`, `reikaProvisional=0`).
- **Track 2 — Zero-Dependency `npx` Universal Installer & CI (`PASS`):**
  - Paket ESM `xyn-personas` v1.0.0 ([package.json](../../package.json), [bin/xyn.mjs](../../bin/xyn.mjs), [cli/](../../cli/targets.mjs)) mendukung 12 target resmi (6 Layer 1 Native + 6 Layer 2 Universal) dengan deteksi ketat (`cli/detect.mjs`), Hermes safe-install, pre-flight conflict check, dan 12/12 unit/contract test (`node --test tests/cli/test_npx_installer.mjs`).
  - GitHub Actions CI menjalankan matrix Python `3.10`–`3.13` (`validate`) dan Node `20`, `22` (`validate-node`).
- **Track 3 — Native 21/21 Persona Competency Acceptance (`PASS`):**
  - Seluruh 21 persona (`XYN-01`–`XYN-21`) dieksekusi live melalui `codex exec --json` (`codex-cli 0.173.0`) dengan native `spawn_agent`, pembacaan `personas/<slug>/competencies/SKILL.md` terverifikasi dari rollout `codex_home_sessions`, serta independent Maker-Checker QA (`XYN-13`, dan `XYN-14` untuk `XYN-13`).
  - `python -m xyn verify-dispatch build/track3-native-21/consolidated-dispatch-ledger.json --phase w29 --phase w30 --phase w31` -> **`verdict: "PASS"`** (21/21 `claim: "NATIVE"`, `status: "PASS"`).
  - `python tools/validators/audit_evidence.py` -> **`21/21 EVIDENCE_CONSISTENT`**.
  - Ringkasan receipt tersimpan di [2026-12-07-codex-21-receipts.json](../audits/native-competency/2026-12-07-codex-21-receipts.json), dan matriks diperbarui di [native-competency-acceptance.md](../audits/native-competency-acceptance.md) serta [ACCEPTANCE-MATRIX.md](../audits/ACCEPTANCE-MATRIX.md).

---

## Catatan Batas Portabilitas & Probe Opsional

- Eksekusi native live terverifikasi pada **Windows 11 + Codex CLI `0.173.0`**; perilaku runtime live di host eksternal lain tetap host-specific sesuai deklarasi `CAPABILITIES.md`.
- Probe eksternal opsional yang membutuhkan kredensial atau aplikasi GUI manual (`LiveGeminiTransport` dengan `GEMINI_API_KEY`, Telegram DM `/xyn status` dengan `TELEGRAM_BOT_TOKEN`, dan Antigravity IDE desktop GUI E2E) berada di luar gerbang otomatis repositori.

---

## Perintah Verifikasi Utama

```sh
npx github:rzqllh/xyn-persona-system detect
npx github:rzqllh/xyn-persona-system doctor --scope user
node --test tests/cli/test_npx_installer.mjs
py -3.13 -m pytest -q -rs
python tools/validators/scan_public_release.py
python tools/generators/make_manifest.py --check
```
