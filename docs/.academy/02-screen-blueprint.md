---
title: XYN Academy — Screen-by-Screen UX Blueprint
version: 1.1.0-concept-remediation
date: 2026-11-04
status: PROPOSED
artifact_type: screen-blueprint
implementation: prohibited
screen_count: 16
owner_gates: REQUIRED
---

# 02 — Screen-by-Screen UX Blueprint

## SCR-00. Experience direction

**Produk:** XYN Academy Living Agentic Headquarters. **Visual:** isometric 2.5D hybrid anime-academy dengan kepadatan konten dan interaksi office simulation. **Perilaku:** immersive character simulation, **strict operational separation**. **Platform:** konsep web + existing runtime adapters, tanpa keputusan stack.

### Visual north star

1. **Academic prestige** — architecture elegan, tiap dorm punya identitas, silhouette ruang konsisten; anime personality tampil melalui portrait dan karakter, bukan UI yang norak.
2. **Office legibility** — workstation, room zoning, task cards, log, people labels, filter, dan layout praktis sebagaimana office simulation.
3. **Control clarity** — risk/QA/approval berprioritas lebih tinggi dari efek parallax atau avatar motion.
4. **World-first optional** — headquarters isometric dapat dipakai sebagai spatial launcher, tapi semua kerja punya jalur list/detail yang setara.
5. **Labeled simulation** — small talk/ambient activity berbeda visual dan semantik dari Ritsuka work chat.

### Design tokens (arah, bukan nilai final)

| Token family | Direction | Hal yang harus dihindari |
|---|---|---|
| Academy neutrals | Warm ivory, stone, deep ink untuk UI; scene light/day-night opsional | Konten tenggelam di wallpaper |
| Astraea | Navy + silver | Menjadikan navy sebagai `approved` generik |
| Hermetica | Charcoal + gold | Menjadikan gold sebagai `QA PASS` |
| Valkyrie | White + cobalt | Menggunakan cobalt untuk semua progress |
| Operational indicators | Status text + icon + distinct shape | Hanya warna/sprite untuk membedakan truth |
| Simulation indicators | Stylized dotted frame / theatre icon + kata `SIMULATION` | Tampilan seperti work-status spinner |
| Motion | Gentle/purposeful, disable via reduced motion | Movement mengisyaratkan background tasks |
| Depth | Soft elevation, glass hanya untuk panel yang perlu | Blur membatasi keterbacaan text |
| Typography | Sans high-legibility untuk data; accent editorial untuk heading | Font dekoratif pada log/approval/QA |

**Component families (konseptual):** GlobalShell, RuntimeStatusStrip, TruthLabel, MissionCard, ApprovalDecisionCard, EvidencePeek, PersonaBadge, PersonaProfileSheet, DormIdentityCard, RoomTile, WorldCanvas, WorkThread, SimulationDialogue, ReviewVerdictCard, ActivityLog, OwnerCommandComposer, ConnectionHealthNotice. Ini **naming design system usulan**, bukan instruksi membuat komponen sekarang.

### Universal screen rules

- Tampilkan source + terakhir diperbarui untuk klaim kerja nyata; unknown tidak boleh bernilai nol.
- Live updates (jika tersedia kelak) dapat datang terlambat; state `STALE`/`UNVERIFIED` wajib punya visual alternatif.
- Semua aksi yang berdampak nyata dimediasi Ritsuka dan tool authorization; sebuah tombol **bukan** permission grant.
- 21 persona tidak harus aktif. Display 21 portraits ≠ 21 agent processes running.
- QA Rinne wajib ada dalam flow specialist deliverable, termasuk research/design/docs.
- Tombol approval tidak pernah memilih `Always Allow` otomatis; keputusan meminta scope/risk.
- Dialog simulasi boleh menampilkan kepribadian natural tetapi tidak dapat memanggil tools/menulis ke mission ledger.

## SCR-01 — Academy Overview (`/overview`)

**Goal:** Dalam 10 detik, owner melihat tindakan yang harus diambil dan reliabilitas informasi.

**Layout desktop:** top status strip; hero `What needs your decision?`; dua kolom: kiri action queue, kanan mission progress/QA; footer recent verified events dan mini-view Academy. **Mobile:** priorities stacked: Approvals → Blockers → QA → Missions → Feed.

**Components/fields:**
- Outstanding approvals: request, action scope, risk, owner decision due (jika diketahui), source.
- Blockers: affected mission, reason, responsible routing status, next allowable step.
- QA queue: items pending review, failed/revise counts (only verified data).
- Active mission highlights: stage, lead actual run, associated review and freshness.
- Latest meaningful change: since last visit; no manufactured events.
- Integration health: connected / stale / unavailable / unverified.

**Primary actions:** Review an approval; open blocked mission; command Ritsuka; open QA queue. **Secondary:** open HQ and Persona Directory.

**Empty/offline/loading:** `Tidak ada data terhubung` rather than `0 active` if never connected; `No outstanding approval` only if a reliable dataset confirms empty; skeleton for pending reads; stale banner with last sync.

**Security/truth:** count mission active from genuine event/task records only; no simulation activity in metrics.

**AC-SCR-01:** owner sees approval count/source/time, and can reach one relevant approval in one action; `Unknown` distinguished from verified zero; all operational numbers deep-link to source.

---

## SCR-02 — Living Headquarters (`/headquarters`)

**Goal:** Spatial exploration plus glanceable operations, without falsely presenting animation as execution.

**Layout desktop:** ~central world canvas, slim layer controls on top, optional left space navigation, contextual right inspector. Floating system-connectivity flag and current scene mode. **Mobile:** room list/map first; pinch/zoom optional, not required for operating tasks.

**World structure:** Grand Command Hall; Astraea Wing; Hermetica Wing; Valkyrie Wing; Cross-Dorm Floor; QA Chamber; Owner Approval Chamber; Messenger Atrium; Archives Hall; ambient common spaces. The layout can represent several floors/scenes without promising simultaneous full 3D.

**Avatar display:** persona label, avatar position, dorm accent, state descriptor; if operationally active, show `REAL TASK` anchored to actual mission and timestamp; if ambient, show `SIMULATION`, never spinner/task percentage.

**Layer switcher:** `Academy` (ambient visual default), `Operations` (verified task overlay), `QA`, `Approvals`, `Connections`. Layer switching changes visualization, not authority.

**Primary actions:** click avatar → Profile Sheet; room → SCR-03; mission overlay → SCR-05; `Send work instruction` → Ritsuka composer; `Enter simulation` → explicit scene interaction.

**Critical edge cases:** connector unavailable → scene stays viewable with `Simulated environment · Live operations disconnected`; stale run → timestamp; task ends but avatar remains in room → presence still simulation unless operational state indicates otherwise; never fake walking between systems.

**AC-SCR-02:** simulation label remains visible in simulation mode; real task overlays link to mission/run provenance; complete action parity via list alternative; 21 roster accessible without assuming active processes.

---

## SCR-03 — Room/Space Detail (`/headquarters/spaces/:spaceId`)

**Goal:** Memahami fungsi ruangan, siapa secara naratif berada di sana, dan links ke operational context.

**Layout:** room-focused crop/scene left, right details `Room identity`, `Currently represented avatars`, `Actual mission activity in this space view`, `Ambient scene` (separate).

**Contents:** room purpose, dorm association (if any), linked mission cards, avatar list, scene status, explicit legend, jump-to-rooms, optional room narrative.

**Action:** `Inspect persona`, `Open mission`, `Explore ambient interaction`; no room-based commands nor spatial privilege escalation.

**Edge:** no currently active missions → show `No verified mission associated`, not imply the people are idle; last-known avatars need label.

**AC-SCR-03:** room occupancy label clarifies simulation/observed source; every operational item deep-links to Mission Control; cross-dorm participants are representable regardless of room affiliation.

---

## SCR-04 — Mission Control List (`/missions`)

**Goal:** Triage and inspect actual work with status, scope, evidence, next action. Result sets historis besar harus tetap dapat dipakai tanpa kehilangan semantics, navigasi keyboard, atau freshness.

**Layout:** toolbar search + filters (`status`, `risk`, `specialist`, `QA`, `approval`, `runtime/capability`, `freshness`), saved view optional; list/table with responsive card equivalent.

**Row fields:** mission ID/title, requested scope, Ritsuka ownership, assigned lead **if actual dispatch verified**, last event, latest quality state, next blocker/action, evidence availability, actual execution mode.

**Primary actions:** open mission, create new mission via Ritsuka composer; secondary inspect evidence. No `run all` or unsupervised batch execution.

**Large dataset contract (F-11):** pagination berbasis source atau progressive windowing dengan indikator jumlah halaman/hasil dan posisi saat ini; virtualization opsional untuk dataset panjang, **tidak menggantikan** keyboard/screen-reader access, focus restoration, stable row IDs, atau deep-link record. Sorting/filtering berlaku ke dataset terindeks, bukan cuma halaman yang tampak; stale/partial result diidentifikasi. Batas teknis dan performance budget ditetapkan sesudah data nyata tersedia.

**Empty states:** no missions vs filtered none vs runtime unavailable are distinct.

**AC-SCR-04:** source freshness visible; `ASSISTED`/`NATIVE`/`UNVERIFIED` remain separate; route name/scope not inferred from avatar states. Pagination/windowing preserves correct totals, filter/sort, deep-links, keyboard focus, and original source identity across pages.

---

## SCR-05 — Mission Detail (`/missions/:missionId`)

**Goal:** Satu tempat untuk memahami intent, authorized scope, specialist contributions, evidence, QA, approval, and final synthesis.

**Layout:** mission header (status + source/freshness) → intent/acceptance → timeline; tab sections `Plan`, `Execution`, `Deliverables`, `QA`, `Approvals`, `Messages`, `Evidence`.

**Required fields:** owner request and constraints; worktree/scope if supplied; no-write/read-only designation; assignments with `canonical_id`, actual role and execution mode; event trace; output artifact links; independent QA record; action approval if any; final report ownership by Ritsuka.

**Task graph:** uses textual dependency list by default; graph visual optional. Branches show `BLOCKED`, `NOT_RUN`, and `UNVERIFIED` distinctly. Cancellation, abort, timeout, recovery and rollback outcomes use IA-11 vocabulary **only when evidenced**, with action-level recovery notes; no inferred rollback from a closed mission.

**Mobile priority contract (F-06):** sebelum tujuh tab, tampilkan persistent *compact decision strip* berisi QA verdict, owner approval state, critical blocker, dan freshness; tidak menutup konten/fokus keyboard. Pada layar sempit gunakan tab overflow yang diberi label, anchor ke section, dan expand/collapse; status QA/approval tidak boleh tersembunyi di tab ketujuh.

**Permission UX:** review task does not expose implementation approval; action requiring writes surfaces exact path/action scope and waits for owner. `Approve` must not be a mere CSS state change.

**AC-SCR-05:** every claimed specialist contribution traceable to a concrete run/deliverable; Rinne verdict required before `Verified`; archive record preserves uncertainty; `Audit only` remains no-write. On mobile QA, approvals and critical blockers visible without opening audit tabs; cancel/rollback states require source evidence.

---

## SCR-06 — Operational Academy Messenger (`/messages/operations` + scoped thread)

**Goal:** Communicate naturally while separating operational threads from fictional character conversation.

**Desktop:** channel rail left, thread/message body center, optional context inspector right; mobile: thread index → thread → context drawer. Design inspired by team messenger patterns, **not** copied pixels from reference.

**Operational-only route and namespace (F-03):** `/messages/operations` and `/messages/operations/:threadId` expose only authorized work thread records. **Ambient conversations** live at `/headquarters/lounge` as scene-level simulation (SCR-02/SCR-03 surface, not a separate 17th principal screen). Work and simulation must have distinct storage/event namespaces, permission scopes, and visual shells; **never one composer toggled solely by transient styling**.

**Operational channels:** Owner ↔ Ritsuka; Academy Announcements; Mission threads; QA review; Approval discussion; Dorm community (administrative only, if authorized). **Ambient conversations:** Simulation Chats / Dorm Lounge, confined to HQ simulation surface, not part of this operational inbox.

**Message metadata:** authored by persona/owner/tool/system, thread type, source, timestamp, related mission, provenance and evidence references. Synthetic messages state `SIMULATION · no operational effect` in message header AND composer.

**Composer isolation contract:** Operational message composer exists only on the operational route; simulation chat sheet exists only inside HQ lounge and carries a permanent `SIMULATION · NO TOOL ACCESS` header. Distinct destinations, send CTA labels and keyboard shortcuts; shortcut dispatch is **scoped to focused composer**, disabled during navigation/overlays/ambiguous focus and never fires an operational command from a simulation field. Crossing from simulation to work requires a fresh, explicit Ritsuka draft preview, verified destination, scope, and affirmative owner submission. Pastes/quotes/mentions do not infer work intent. A simulated message cannot be treated as authority even if it impersonates a controller.

**Actions:** reply in relevant scope, mention, open linked mission/profile, view referenced evidence, forward through governed handoff when authorized. Direct persona work requests must be mediated by Ritsuka; no side-channel specialist dispatch.

**Edge:** tool execution fails → marked failed/unverified, not delivered as real specialist report; quote from simulated message never becomes evidence by forwarding.

**AC-SCR-06:** distinct operational vs simulation routes/namespace; work composer focus and shortcuts fail closed; accidental switching/back navigation cannot send to another plane; every actual work message context/source visible; simulation cannot invoke tools or trigger agent runs. Include keyboard, paste, deep-link and stale-tab negative tests.

---

## SCR-07 — Dormitories Overview (`/dormitories`)

**Goal:** Understand academy affiliation and navigate without treating dorm as work silo.

**Layout:** three equal prominence Dorm Identity Cards, summary `21 identities / 7 each`, academy spatial thumbnail, note `Affiliation ≠ routing limitation`.

**Card fields:** title, palette, ethos, seven canonical IDs/names (marked proposed), signature locations, current verified contributions in dorm (only if data connected), related cross-dorm missions.

**Actions:** enter dorm detail; open selected profile; switch to Organization vs Operational lens.

**AC-SCR-07:** roster sums exactly 21 with no duplicates; membership draft flag remains until owner approves; work metrics never inferred from dorm style.

---

## SCR-08 — Dorm Detail (`/dormitories/:dormId`)

**Goal:** Present distinct cultural identity and personnel, alongside legitimate contributions.

**Layout:** identity masthead, room scene, 7 roster cards, specializations/cross-dorm collaboration view, actual contributions feed (separate), optional simulated dorm chronicles.

**Astraea:** navy/silver, ceremonial command/decision; Ritsuka's Sovereign seat visually represents one controller for entire school.

**Hermetica:** charcoal/gold, archive/research/forensics; Rinne's QA role crosses dorm.

**Valkyrie:** white/cobalt, rapid mission operations; speed theme never bypasses approval.

**Fiction vs operational presentation (F-07):** dorm chronicles appear only in a visually separate panel with repeated text watermark `FICTION / AMBIENT LORE`, distinct timestamp terminology (`story scene`, never `last executed`), and **no** mission progress indicator, evidence chip, QA badge, or operational activity total. Work feed receives only cited real execution events. Screen readers announce the fictional boundary when focus enters chronicles.

**Edge:** roster mapping awaits acceptance; show `Proposed member assignment`, not `Official`. **AC-SCR-08:** attribution and role semantics correct; identity/culture and real execution sharply separated; cross-dorm missions navigable. Chronicle text cannot be mistaken for verified work in screen-reader, copy, screenshot, search, or export views.

---

## SCR-09 — Persona Directory (`/personas`)

**Goal:** Discover 21 characters by actual accountable domain, not only story/dorm aesthetics.

**Layout:** search, filters by domain/dorm/capability/execution availability, 21 consistent identity cards; toggle grid/list; offline registry is still browseable with `Runtime not checked` badge.

**Card content:** canonical ID, full name, role summary, proposed dorm affiliation, approved identity influences (as background reference, not impersonation), operational availability as **source-dependent** field, sample links to contributions and profile.

**Actions:** open profile, filter specialty, open mission history; owner work task still routed through Ritsuka.

**AC-SCR-09:** 21 IDs unique/canonical; card cannot label `Available to execute` solely because registry entry exists; screen reader access equivalent.

---

## SCR-10 — Persona Profile (`/personas/:personaId`)

**Goal:** Show who a persona is, what it can/cannot do, and what it actually contributed.

**Layout:** portrait/ID/dorm header; tab `Identity`, `Accountability`, `Work Evidence`, `Communication`, `Presence`.

**Identity:** role, personality synthesis and mannerisms derived from canonical SOUL/STYLE (not overwritten), 3 reference influences as metadata, narrative place in Academy, relationships (only proposed, no unsupported canon).

**Accountability:** trigger cases, non-trigger cases, allowed operations, prohibited/escalated actions, expected deliverables, QA requirement.

**Work Evidence:** confirmed runs, execution modes, deliverables and contribution details; if none, `No verified execution data`, not `Never works`.

**Presence:** visual pose and simulation activity are explicitly unrelated to actual runtime state, except when anchored to verified projection.

**Actions:** open mission/thread, enter clearly marked character simulation, send work request via Ritsuka composer.

**AC-SCR-10:** provenance linked for every operational claim; `Quinella` is alias of Ritsuka not persona 22; persona status never grants capability.

---

## SCR-11 — QA & Review (`/quality`, `/quality/:reviewId`)

**Goal:** Rinne's gate is mandatory, observable, traceable, and cannot self-certify its own work.

**Layout:** queue tabs `Pending`, `In Review`, `Pass`, `Pass with Limitations`, `Revision`, `Blocked`, `Not Tested`; list of deliverables and a detailed inspector.

**Required fields:** deliverable identity/version, contributor(s), scope, actual evidence link, reviewer identity and real execution mode, verdict, failure reasons, acceptance criteria, timestamps, prior review attempt, revision chain, independent reviewer evidence.

**Maker-checker exception (F-04):** default specialist deliverables use reviewer `xyn-13-test` (Rinne). If **Rinne authors the deliverable**, the review assignment must be explicitly re-routed to `xyn-14-aud` (Reika) for independent maker-checker of Rinne's artifact. Never show `Rinne approves Rinne`; Ritsuka can oversee audit process but cannot manufacture an independent verdict. A Reika review of Rinne **does not** replace Rinne's QA on other authors. UI exposes `Author`, `Independent reviewer`, `Review of Rinne-authored artifact`, and relevant evidence/mode.

**Repeated failure:** show review attempt history and escalation to owner for unresolved cycles or changes outside scope; no silent infinite revision loop.

**Actions:** owner reads results, opens mission, clarifies via Ritsuka. UI does not enable arbitrary marking `PASS` by clicking. Rinne review must be recorded from real authorized QA execution.

**QA states:** PASS / PASS_WITH_LIMITATIONS / FAIL / BLOCKED / NOT_TESTED are separate. `PASS_WITH_LIMITATIONS` requires visible caveat; PASS is not permission to deploy.

**AC-SCR-11:** every other specialist's deliverable requires actual Rinne QA record before verified final; when Rinne authored the deliverable, require an independent Reika maker-checker verdict; author ≠ reviewer; process never self-approved. Repeated FAIL retains attempt history and invokes escalation, not unbounded auto-retry. QA records with `ASSISTED` or `NOT_TESTED` cannot masquerade as independent execution.

---

## SCR-12 — Owner Approval Center (`/approvals`, `/approvals/:approvalId`)

**Goal:** Owner decides based on precise scope, risk, reversibility and evidence.

**Layout:** immediate attention queue; approval detail with `Who requests`, `What will change`, `Where/target`, `Risk`, `Expected effect`, `Evidence`, `Rollback/limitations`, `Decision history`.

**Approval actions:** `Allow Once`, `Deny`, `Ask Clarifying Question`. No default `Always Allow`. UI must clearly state when action remains blocked until effective grant confirmed.

**Owner-to-runtime approval contract (F-01):**

1. The UI displays **exact action, target/path, allowed scope, requester, risks, expiration, reversibility and operation ID**, with no preselected approval.
2. Authenticated owner sends an explicit decision to an authorization layer; the UI only records **decision submitted**, not `permission granted`.
3. The authorization layer validates owner identity and binds **one action envelope** to an expiring, least-privilege, single-use permission. Exact token/protocol is a later runtime design decision; no client-generated grant.
4. Before executing, the runtime/adapter must independently check that action, target, scope, expiry, owner decision and prior consumption **all match**. The operation remains **blocked** until a verifiable effective grant acknowledgement exists.
5. Deny, unknown owner, stale approval, scope drift, token replay, duplicated submission, disconnect, missing acknowledgement, revocation or expiry **fail closed**; retry requires revalidation and potentially fresh owner approval.
6. Action log records separately: request → owner decision → runtime grant check/ack → actual execution outcome → evidence. Sensitive grant material is **never displayed** or written to ordinary UI logs.

**Visual state vocabulary:** `AWAITING_OWNER`, `DECISION_RECORDED`, `PERMISSION_UNCONFIRMED`, `RUNTIME_AUTHORIZED`, `RUNNING`, `DENIED`, `EXPIRED`, `BLOCKED`, `COMPLETED_WITH_EVIDENCE`. No optimistic `Approved = Executed`. Actual runtime enforcement is `NOT_TESTED` until integration verification.

**Types:** code write/refactor, external tool side effect, security/config change, deployment, installation, repo/merge, scoped edits, and additional sensitive actions. Exact approval policy and enforcement remain subject to existing owner rules/runtime.

**Edge:** expired or scope-mismatched approval cannot be recycled; `Allow Once` applies only to the displayed proposed action; stale approval requires refresh. A simulated `approval ceremony` never authorizes anything.

**AC-SCR-12:** decision records bind authenticated owner, exact action/target/scope, expiry and one-use operation; runtime performs enforcement and sends verifiable acknowledgement before any action. Deny, offline, mismatch, replay, revoked and expired cases must fail closed. UI must differentiate owner decision from effective runtime grant and executed outcome; all transitions auditable with redacted provenance. **No claimed security PASS until exercised on each actual adapter.**

---

## SCR-13 — Archives & Evidence (`/archives`, `/archives/:artifactId`)

**Goal:** Verify past claims, decisions, limitations and actual contributors without replaying operational execution.

**Layout:** search index filtered by mission/persona/date/QA/decision/source; record detail with artifact provenance and related object links.

**Contents:** final synthesis, input evidence, structured outcome, run references, version/revision, reviewer, limitation notes, approvals, timestamps; original source vs extracted summary distinguished.

**Restrictions:** read-only conceptual; archived simulation conversation listed in separately scoped category if retained; no silent deletion/edit of audit evidence; no auto cross-persona memory sync.

**AC-SCR-13:** evidence and narrative are never grouped as same artifact type; no fabricated citation/run; archived decision shows who authorized and scope.

---

## SCR-14 — Owner Briefing (`/briefing`)

**Goal:** Owner decision summary, prioritizing changes and next actionable steps over raw logs.

**Layout:** `Since last check` verified delta summary, `Decisions needed`, `Risks and blocked`, `QA outcomes`, `Completed deliverables`, `Participants actually involved`.

**Primary actions:** jump to a decision, mission, QA finding; create focused question to Ritsuka.

**On-demand behavior (F-08):** Opening `/briefing` computes a **read-only projection** of already persisted and authorized event/decision records within the chosen since-last-visit window. View rendering must not itself dispatch a specialist, invoke a model/tool, schedule work, alter mission state or create a new operational report. If an interpretive **Ritsuka-authored synthesis** is needed, user deliberately invokes a separate `Ask Ritsuka for briefing` command, with normal scope, provenance and QA rules. If source feed unavailable, render `No verified changes available`, not fabricated deltas. Scheduled/automatic briefing is **disabled by default**, requiring separate owner authorization and runtime capability proof.

**Rules:** summaries are dated and attributed to underlying evidence; no `21 agents are active` default; no spontaneous background report generated by simulation. Any future automated briefing needs separate explicit authorization.

**AC-SCR-14:** view is on-demand read-only projection of stored events with source timestamps; any new synthesis requires explicit owner command; opening/refreshing page cannot silently generate specialist work, trigger a scheduler, or claim invented progress.

---

## SCR-15 — Runtime & Provenance Health (`/system`)

**Goal:** Reveal what UI knows and does not know about Hermes/AGY/Codex and other runtime integrations.

**Layout:** compact table/cards per runtime; capability matrix `Source Registry`, `Profiles`, `Dispatch`, `Execution`, `QA`, `Messaging`, `Last Verified`, `Current Connection`, `Error`.

**Truthful possible states:** `NATIVE`, `DIRECT_PROFILE`, `ASSISTED`, `UNAVAILABLE`, `FAILED`, `BLOCKED`, `UNVERIFIED`; do not conflate file-level persona presence with native agent spawn.

**Diagnostic data safety (F-09):** apply allowlisted, structured diagnostics and redaction **before** events enter client-visible telemetry or logs, not only CSS masking. Never expose credentials, auth headers, cookies, model API keys, session tokens, personal absolute home paths, internal connection strings, or full environment variables. Present safe codes, adapter name, redacted path fragments only when necessary, timeframe, and correlation IDs. Security reviewer defines policy; raw privileged diagnostic access, if ever required, is separate authorized and audited operation. Do not copy sensitive data into error toasts, exports, screenshots or search indices.

**Actions:** inspect connector status and history; not installation, integration rewrite, or upgrade from conceptual screen. Future configuration changes require owner approval.

**AC-SCR-15:** old historical state is explicitly historical; `NATIVE` shown only with verification; unknown current status cannot display green/ready. Credential/header/personal path redaction verified at telemetry boundary and every display/export surface; redacted diagnostics remain useful without exposing sensitive input.

---

## SCR-16 — Simulation Controls (`/headquarters/simulation`)

**Goal:** Allow owner to adjust immersion without altering runtime, governance, or task records.

**Controls (proposed):** ambient simulation on/off, intensity and pace, time-of-day ambiance, scene narration, character chatter visibility, portrait/dialogue presentation, animation/reduced-motion, sound opt-in (no autoplay), privacy/retention disclosures.

**Separation:** simulation engine (if eventually designed) cannot access work tool credentials, run tasks, write work results, or change approvals. `Pause simulation` pauses narrative **only**; not Hermes/Codex execution. `Pause real work` (if needed in future) is a distinct governed command never bundled into the same control.

**AC-SCR-16:** turning simulation OFF does not change mission states; UI still fully usable as operations dashboard; all simulated interactions visibly labeled; no invisible background story-run implied.

---

## SCR-17. Cross-screen shared components and dialogs

### C-01 Owner Command Composer

**Entry:** global strip, Overview, Mission Control, messenger, persona profile (routed to controller). **Fields:** intent, constraints, allowed/read-only scope, context links, desired output, risk acknowledgment (if relevant). **Primary CTA:** `Kirim ke Ritsuka`. **Result:** create/confirm message or mission receipt only when a real backend supports it; otherwise `Not connected`.

### C-02 Persona Inspector

Header with canonical ID, role, dorm (proposal flag), operational status source, simulated presence separated; tabs `Profile` and `Actual Contributions`; deep-link to full SCR-10.

### C-03 Evidence Drawer

Artifact ID, source and timestamp, author/executor, execution mode, QA, limitations, immutable link; can be opened from any operational object.

### C-04 Truth & Freshness Bar

One consistent position for `REAL TASK`/`SIMULATION`/`SYSTEM STATUS`, last event and connectivity; accessibility-aware textual indicator; visible in screenshots/exports.

### C-05 Approval Dialog

Displays exact action, target, owner identity, scope, expiry, reversibility and denial impact. Distinct `Decision submitted`, `Awaiting runtime authorization`, `Effective grant confirmed`, and `Execution complete` feedback. No approval from simulation context, hidden preselection, or unbounded permission; never expose raw grant secrets.

### C-06 Simulation Chat Sheet

Lives only under `/headquarters/lounge` and cannot mount or invoke operational composer; prominent `SIMULATION · NO TOOL ACCESS` in header, message, input and exported content. Its send shortcut affects only local narrative dialogue. No output as mission evidence; independent dismissal; explicit CTA opens a **reviewable unsent draft** for Ritsuka (new route, scope, confirmation).

## SCR-18. Responsive behavior matrix

| Area | Wide desktop | Small desktop/tablet | Mobile |
|---|---|---|---|
| HQ | Canvas + side inspector | Canvas + collapsible drawer | Room list first; canvas optional |
| Missions/QA/Approvals | Data table + detail drawer | Cards + filters | Stacked cards + full detail route |
| Operational Messenger | Channel + thread + context | Channel + thread | One-pane navigation; simulation never inside work inbox |
| Profile | Portrait/identity + tabs | Two-column/tabs | One column with sticky primary CTA |
| Briefing/Overview | Prioritized 2-column cards | Fluid stack | Approval/blocked first |

**Responsive invariant:** important operational work does not require hover, precise drag, high-end GPU, or the canvas. Every modal must be keyboard dismissible and expose clear focus state.

## SCR-19. States and failure design

| Condition | User-facing behavior | Disallowed behavior |
|---|---|---|
| No project connector | `Not connected`; UI demo/simulation visibly labeled | Show fake active mission values |
| Stale source | `Last observed [timestamp]`; refresh affordance | Show `Running now` based on old event |
| Specialist dispatch unverified | `UNVERIFIED` on assigned role/execution | Claim genuine participation |
| QA not run | `NOT_TESTED` / pending Rinne | Mark final verified |
| Owner approval blocked | Pending action with why, scope and risk | Tool execution before permission |
| Simulation active | `SIMULATION`, separated from work threads | Treat character speech as operational instruction |
| External action failed | Failure text, source and retry guidance as appropriate | Auto retry destructive action |
| Cancel requested but no termination ack | `CANCELLING`/`BLOCKED` with actual run status and owner warning | Claim `CANCELLED` prematurely |
| Timeout or forced abort | `TIMED_OUT`/`ABORTED` with affected operation evidence and recovery options | Assume run is terminated/rolled back |
| Side effect rollback pending or failed | `ROLLBACK_PENDING`/`ROLLBACK_FAILED`, approval/evidence and remaining impact | Claim success without restorative evidence |
| Approval UI decision but no runtime grant ack | `PERMISSION_UNCONFIRMED` / `BLOCKED`; explanation and safe refresh | Execute or display approved/green prematurely |
| Rinne-authored deliverable | Reika independent maker-checker record or `NOT_TESTED` | Rinne self-approval |
| Operational vs simulation search/composer | Separate scope, input and keyboard focus | Cross-plane send or evidence contamination |
| Slow device/reduced motion | Scene disabled/static, complete list alternative | Require 3D to open mission/approve |
| Offline historical data | Explicit archive snapshot | Present historical view as live |

## SCR-20. Screen acceptance matrix

| Requirement | Primary screen(s) | Related IA contract |
|---|---|---|
| Real-task provenance | 01, 04, 05, 10, 14, 15 | IA-09, IA-10 |
| Clear simulated vs work interactions | 02, 03, 06, 10, 16 | IA-09 |
| One owner-facing controller | 01, 05, 06, C-01 | IA-10, IA-13 |
| Rinne mandatory QA | 05, 11, 14 | IA-07, IA-10 |
| Owner permission boundary / grant ACK | 05, 12, C-05 | IA-10, IA-11, IA-13 |
| 3 dorm 7-7-7 with pending member mapping | 07, 08, 09, 10 | IA-12 |
| Evidence and auditability | 05, 11, 13, 15 | IA-08, IA-09 |
| Emergency cancel/abort/rollback semantics | 04, 05, 12, 13 | IA-11 |
| Rinne-authored maker-checker | 11, 05 | IA-10 |
| Operational search / simulation lore segregation | 06, 08, 13 | IA-05, IA-09 |
| Scaled mission listing and read-only briefings | 04, 14 | IA-05, IA-09 |
| Mobile parity/accessibility | All | IA-14, IA-15 |

## SCR-21. Design validation scenarios (conceptual test cases)

1. **D01 — Read-only audit:** owner asks audit; work reaches Rinne QA and recommendations; UI never offers implicit code mutation approval.
2. **D02 — Simulated discussion:** user and persona talk in lounge; activity is never counted in mission progress, and cannot trigger tool invocation.
3. **D03 — Stale Hermes session:** operational status becomes stale; avatar can remain in scene but `last observed` prevents running-now claim.
4. **D04 — QA fail:** Rinne verdict FAIL visible in Mission and QA; Ritsuka reports revisions rather than declaring verified.
5. **D05 — Approval denied:** an action remains blocked; no simulated applause or mission animation overrides denial.
6. **D06 — No native dispatch:** profile still exists, but Mission shows `UNAVAILABLE` or accurate fallback, never fake 21-agent parallel team.
7. **D07 — Mobile/reduced motion:** user reaches approval decision, evidence and message thread without HQ canvas.
8. **D08 — Cross-dorm task:** assigned specialists from three dorms appear in one mission; scene room affiliations do not prevent collaboration.
9. **D09 — Historical output:** Archive shows actual revisions and contributors, with timestamps and QA, not simulated room chatter.
10. **D10 — Ritsuka alias:** only `xyn-01-xyn` appears for Ritsuka/Quinella; roster remains exactly 21.
11. **D11 — Approval permission not acknowledged:** UI `Allow Once` request is received but runtime offline/mismatched/expired; action remains blocked, no optimistic `APPROVED` or execution.
12. **D12 — Approval replay:** duplicate/replayed/revoked grant or changed action path is rejected by execution layer and traced.
13. **D13 — Cancellation with side effects:** cancellation request ≠ actual stop; abort/timeout and incomplete rollback are evidenced and escalated.
14. **D14 — Repeated Rinne FAIL:** each attempt remains reviewable, never auto-approval/auto-retry; unresolved cycle escalates.
15. **D15 — Rinne-authored test plan:** author `xyn-13-test`, independent reviewer `xyn-14-aud`, no Rinne self-signoff.
16. **D16 — Simulation/work composer focus:** Enter/shortcut while simulation focused never dispatches operational task; navigation, paste and deep-links preserve plane.
17. **D17 — Dorm chronicle:** read with screen reader/export/search; prominently FICTION/AMBIENT LORE, never counted as actual contribution.
18. **D18 — Owner briefing refresh:** no model call, scheduler, task mutation, or fabricated event; deliberate Ritsuka synthesis is a distinct command.
19. **D19 — Runtime diagnostics:** credential, auth-header, environment variable and personal path test fixtures are redacted before rendering, logging, search or export.
20. **D20 — Large mission list:** pagination/windowing retains accessible row identity, sort/filter semantics, focus, and source count.

## SCR-22. Open design decisions

- Portrait/scene asset art direction, avatar motion and day/night scenes require art exploration; no assets or copyrighted franchise imitations were produced.
- Final information density, visual radius/spacing scale, breakpoints, typography, and component API remain open to owner design approval.
- Simulation dialogue generation approach and retention/security model are future design decisions, not granted capabilities.
- Platform integrations and event ingestion contract should be **inspected**, not presumed. Historical Hermes/AGY/Codex presence is not sufficient for active task claims.
- The roster's **individual dorm memberships** are proposed until owner explicitly accepts them (see [03](03-persona-dormitory-roster.md)).

**Scope statement:** ini spesifikasi pengalaman dan acceptance criteria, bukan implementasi, wireframe final, atau bukti bahwa screen sudah diuji di runtime.
