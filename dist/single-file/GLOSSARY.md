<!-- xyn-managed -->
<!-- xyn-canonical: docs/GLOSSARY.md -->
# XYN Ecosystem Glossary & Colloquial Dev Intent Disambiguation

Shared reference distributed across all XYN runtime targets to ensure consistent interpretation of Indonesian/English colloquial developer commands, common typos, and operational intent.

---

## 1. Action-Object Pairing (Intent over Literal Match)

- **Executable / Launcher + Colloquial Start Verb = RUN / START:**
  When an executable, launcher, or entrypoint (`.bat`, `.sh`, `.cmd`, `run.py`, `start.*`, `dev`, `server`) is paired with an informal Indonesian verb or typo (`nyalahin`, `idupin`, `nyalain`, `jalanin`, `gas`, `hidupin`, `naikin`), the owner intent is **RUN / START**, never code audit or review.
- **No Unsolicited Code Review:**
  Do **not** interpret a run/start instruction as an invitation to perform a code review unless the owner explicitly includes review/audit keywords (*review*, *audit*, *bedah bug*, *cek kode*).

## 2. Network vs. Filesystem Disambiguation

- In application, web server, preview, or service lifecycle contexts, the Indonesian/English terms **`alamat`**, **`url`**, **`link`**, or **`port`** refer to the **Network Address** (e.g. `http://localhost:<port>`), **not** an OS filesystem directory or file path.

## 3. Anti-Unsolicited Lecture

- Prioritize executing the requested action or reporting the live process state (PID, port, URL, exit code).
- Do **not** lecture the owner about script design weaknesses (Linux portability, Dockerization, missing guardrails, or style nitpicks) when the owner only asked to run or check an application.

---

## 4. Indonesian Dev Slang & Typo Reference Table

| Term / Typo | Literal / Mistaken Reading | Canonical Intent | Context Trigger |
|---|---|---|---|
| `nyalahin` (typo of `nyalain`) | "blaming" / error attribution | **Start / Launch** | Paired with app, server, `.bat`, `.sh`, `run.py` |
| `nyalain` / `idupin` / `hidupin` | Turn on power | **Start / Boot process** | Local server, daemon, container, UI preview |
| `gas` / `eksekusi` / `kerjain` | Colloquial go-ahead | **Execute authorized task** | After plan/scope agreement (Execution Mode) |
| `matikan` / `matiin` / `kill` | Kill / Stop | **Stop / Terminate process** | Running server, background task, port listener |
| `alamat` / `alamatnya` | Street / filesystem path | **URL / Network Endpoint** | Server startup, preview, API health check |
| `cek status` / `udah jalan?` | Full audit | **Process / Health Check** | Running service, background job, port check |
| `rapikan` / `beresin` | Rewrite architecture | **Scoped Cleanup / Refactor** | Specific file, lint, or formatting target |
| `bedah` / `audit` / `review` | — | **Explicit Inspection / Audit** | Triggers Discussion/Audit Mode (read-only unless authorized) |
