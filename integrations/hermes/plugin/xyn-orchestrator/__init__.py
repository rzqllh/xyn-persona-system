"""XYN orchestrator plugin: /xyn in Telegram and optional model tool.

No core monkeypatch, credential reads or provider changes. Relies on Hermes gateway
identity from the registered command, plus an independent local owner allowlist.
"""
from __future__ import annotations

import json
import os
import pathlib
import threading

from .xyn_bridge import (
    AUDITOR,
    ID_TO_SLUG,
    MAX_TASK,
    QA,
    ROSTER,
    SLUG_TO_ID,
    BridgeError,
    HermesRunner,
    explicit_qa_verdict,
    qa_has_reasoning,
    run_bridge,
    save_report,
)

_LOCK = threading.Lock()
_ROOT = pathlib.Path(__file__).resolve().parent
_ALLOWED_PLATFORMS = frozenset({"local", "cli", "tui", "desktop"})


def _policy() -> dict:
    path = _ROOT / "owner-allowlist.json"
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
        raise BridgeError("Owner allowlist missing or invalid; plugin disabled")
    try:
        policy = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        raise BridgeError("Owner allowlist unreadable") from exc
    if not isinstance(policy, dict) or set(policy) != {"telegram_user_ids"}:
        raise BridgeError("Invalid owner allowlist schema")
    ids = policy["telegram_user_ids"]
    if not isinstance(ids, list) or not 1 <= len(ids) <= 10 or not all(isinstance(v, str) and v.isdecimal() and len(v) <= 20 for v in ids):
        raise BridgeError("Invalid Telegram user IDs")
    if len(ids) != len(set(ids)):
        raise BridgeError("Duplicate Telegram user IDs")
    return policy


def _legacy_session_context() -> tuple[str, str, str]:
    """Read verified gateway ContextVars on Hermes v0.22.2.

    The v0.22.2 slash dispatcher invokes handlers with just raw_args but scopes
    HERMES_SESSION_* ContextVars around the call, carrying them to executor.
    The newer dispatcher also supplies transport source/platform kwargs directly.
    Never read model arguments or Telegram display names as identity.
    """
    try:
        from gateway.session_context import get_session_env
        platform = str(get_session_env("HERMES_SESSION_PLATFORM", ""))
        user_id = str(get_session_env("HERMES_SESSION_USER_ID", ""))
        chat_type = str(get_session_env("HERMES_SESSION_CHAT_TYPE", ""))
        return platform, user_id, chat_type
    except ImportError:
        return "", "", ""


def _authorized(platform: str | None, source=None) -> bool:
    legacy_platform, legacy_user, legacy_chat_type = _legacy_session_context()
    # A gateway-supplied explicit platform takes precedence over legacy context.
    explicit = platform.lower() if isinstance(platform, str) and platform else ""
    inherited = legacy_platform.lower()
    if explicit and inherited and explicit != inherited:
        return False  # conflicting transport identities: fail closed
    plat = explicit or inherited
    if plat == "telegram":
        if source is not None:
            user_id = str(getattr(source, "user_id", ""))
            chat_type = str(getattr(source, "chat_type", "")).lower()
        else:
            # Old 0.22.2 has no source kwargs; require scoped gateway vars.
            if legacy_platform.lower() != "telegram":
                return False
            user_id, chat_type = legacy_user, legacy_chat_type.lower()
        # When both the old scoped context and explicit source are supplied,
        # conflicting identities must not choose the more permissive value.
        if source is not None and inherited == "telegram":
            if legacy_user and legacy_user != user_id:
                return False
            if legacy_chat_type and legacy_chat_type.lower() not in {"dm", "private"}:
                if legacy_chat_type.lower() != chat_type:
                    return False
        # Hermes' canonical DM chat_type is 'dm', not Telegram's 'private'.
        if chat_type not in {"dm", "private"} or not user_id.isdecimal():
            return False
        return user_id in _policy()["telegram_user_ids"]
    return plat in _ALLOWED_PLATFORMS



def _verified_provenance(trace: dict) -> str:
    """Build verifiable review attribution from actual subprocess outcomes, never the LLM summary.

    Refuse to claim an accepted QA chain if the structured evidence is inconsistent.
    """
    state = trace.get("state")
    mode = trace.get("mode")
    items = trace.get("specialists", [])
    verification = trace.get("verification", {})
    if not isinstance(items, list) or not isinstance(verification, dict):
        raise BridgeError("Malformed orchestration trace")
    if mode == "CONTROLLER_DIRECT":
        if items or verification.get("qa_accepted", 0) or verification.get("qa_total", 0):
            raise BridgeError("Direct conversation contains fabricated QA attribution")
        return "XYN_PROVENANCE=CONTROLLER_DIRECT (no specialist QA)"
    if state != "COMPLETED":
        return "XYN_PROVENANCE=UNVERIFIED (inspect local evidence)"
    if mode != "DIRECT_PROFILE" or not 1 <= len(items) <= 3:
        raise BridgeError("Completed orchestration trace lacks specialist evidence")
    attested = []
    for item in items:
        if not isinstance(item, dict):
            raise BridgeError("Malformed specialist evidence")
        profile = item.get("profile")
        reviewer = item.get("qa_profile")
        verdict = item.get("qa_verdict")
        expected = AUDITOR if profile in (QA, ID_TO_SLUG.get(QA)) else QA
        detail = str(item.get("qa_detail", ""))
        if (item.get("status") != "COMPLETED" or item.get("mode") != "DIRECT_PROFILE"
                or item.get("qa_mode") != "DIRECT_PROFILE" or not str(item.get("output", "")).strip()
                or reviewer != expected or verdict not in {"PASS", "PASS_WITH_LIMITATIONS"}
                or explicit_qa_verdict(detail) != verdict or not qa_has_reasoning(detail)):
            raise BridgeError("Completed orchestration lacks actual independent QA evidence")
        reviewer_name = "Reika" if reviewer in (AUDITOR, ID_TO_SLUG.get(AUDITOR)) else "Rinne"
        reviewer_slug = ID_TO_SLUG.get(reviewer, reviewer)
        attested.append(f"{profile} -> {reviewer_slug} ({reviewer_name}): {verdict}")
    if (verification.get("qa_accepted") != len(items)
            or verification.get("qa_total") != len(items)
            or verification.get("specialists_completed") != len(items)
            or verification.get("specialists_total") != len(items)):
        raise BridgeError("QA summary counters disagree with per-specialist trace")
    return "XYN_PROVENANCE=" + "; ".join(attested)


def _human_attribution(trace: dict) -> str:
    """Factual, human-scale credits; detailed QA metadata remains in the JSON trace."""
    entries = []
    for item in trace.get("specialists", []):
        prof = item.get("profile", "")
        stable = SLUG_TO_ID.get(prof, prof)
        name = ROSTER.get(stable, prof).split(" — ")[0]
        reviewer = "Reika" if item.get("qa_profile") == AUDITOR else "Rinne"
        verdict = item.get("qa_verdict")
        quality = "lolos" if verdict == "PASS" else "lolos dengan catatan"
        entries.append(f"{name} mengerjakan bagiannya; {reviewer} memeriksa dan menyatakan {quality}")
    return "Yang terlibat: " + "; ".join(entries) + "." if entries else ""


def _friendly_blocker(trace: dict) -> str:
    """Fail closed without sending stack traces or implementation internals to Telegram."""
    specialists = trace.get("specialists") or []
    if not specialists:
        return "Gua belum berhasil menyiapkan pembagian tugasnya, jadi belum ada hasil yang layak gua kirim. Catatan kegagalannya gua simpan untuk diperiksa."
    for item in specialists:
        prof = item.get("profile", "")
        stable = SLUG_TO_ID.get(prof, prof)
        name = ROSTER.get(stable, prof).split(" — ")[0]
        if item.get("status") != "COMPLETED":
            return f"Bagian {name} belum berhasil dijalankan. Gua tahan kesimpulan akhir supaya nggak ada hasil yang cuma seolah-olah sudah dikerjakan. Detailnya tersimpan di catatan lokal."
        if item.get("qa_error"):
            return f"{name} sudah mengerjakan bagiannya, tapi pemeriksaan independen belum berhasil selesai. Gua belum akan menyebut jawabannya terverifikasi. Detailnya tersimpan di catatan lokal."
        verdict = item.get("qa_verdict")
        if verdict in {"FAIL", "BLOCKED"}:
            return f"{name} sudah mengerjakan analisisnya, tapi Rinne menemukan masalah yang belum lolos pemeriksaan. Gua tahan kesimpulannya daripada menyajikan jawaban yang belum layak dipercaya."
        if verdict == "NOT_TESTED":
            if item.get("qa_format_clarification_attempted") and not item.get("qa_format_valid"):
                return f"{name} sudah mengerjakan analisisnya. Rinne juga merespons, tetapi verdict-nya tetap tidak terbaca jelas setelah satu kali klarifikasi. Gua tahan kesimpulan, bukan mengarang tanda lulus."
            return f"{name} sudah mengerjakan analisisnya, tapi Rinne belum bisa memastikannya dari bukti yang tersedia. Gua tandai bagian itu belum terverifikasi, bukan gagal total."
    return "Gua belum bisa menyelesaikan pemeriksaan dengan bukti yang konsisten. Kesimpulan akhirnya gua tahan dan catatannya tersimpan secara lokal."


def _owner_answer(trace: dict) -> str:
    if trace.get("state") != "COMPLETED":
        return _friendly_blocker(trace)
    final = str(trace.get("controller", {}).get("final", "")).strip()
    if not final:
        return "Gua belum mendapat jawaban final yang bisa dipertanggungjawabkan. Catatannya sudah tersimpan."
    # Filter standalone internal protocol lines, not task content, from owner chat.
    final = "\n".join(line for line in final.splitlines()
                       if not line.strip().startswith(("XYN_STATUS=", "XYN_PROVENANCE=", "EXECUTION=", "EVIDENCE_ID="))).strip()
    if len(final) > 3000:
        final = final[:3000].rsplit(" ", 1)[0] + "…\n(Gua ringkas untuk Telegram; hasil lengkapnya tetap ada di catatan lokal.)"
    if trace.get("mode") == "DIRECT_PROFILE":
        return final + "\n\n" + _human_attribution(trace)
    return final


def _execute(task: str, *, platform: str | None, source=None, runner_factory=None,
             machine_meta: bool = False) -> str:
    try:
        if not _authorized(platform, source):
            return "Akses ini hanya buat DM Telegram owner atau sesi lokal yang sah."
    except BridgeError:
        return "Akses XYN belum dikonfigurasi dengan benar. Gua nggak akan menjalankan tugas tanpa otorisasi."
    if not isinstance(task, str) or not task.strip() or len(task) > MAX_TASK:
        return "Tugasnya belum jelas atau terlalu panjang. Kirim satu permintaan analisis yang ringkas, ya."
    if not _LOCK.acquire(blocking=False):
        return "Gua masih mengoordinasikan tugas sebelumnya. Gua selesaikan yang itu dulu supaya hasilnya nggak bertabrakan."
    try:
        runner = runner_factory() if runner_factory is not None else HermesRunner(timeout=150)
        trace = run_bridge(runner, task.strip())
        save_report(trace, pathlib.Path(os.environ.get("LOCALAPPDATA", str(pathlib.Path.home()))) / "XynPersonaRuns")
        # Only valid structured reviewer provenance can authorize a success reply.
        if trace.get("state") == "COMPLETED":
            _verified_provenance(trace)
        answer = _owner_answer(trace)
        if machine_meta:
            verification = trace.get("verification", {})
            answer += (f"\nXYN_STATUS={trace['state']} | EXECUTION={trace['mode']} "
                       f"| QA={verification.get('qa_accepted', 0)}/{verification.get('qa_total', 0)} "
                       f"| EVIDENCE_ID={trace['run_id']}")
        return answer
    except Exception:
        # No source paths, prompts, tokens or stack traces enter owner chat.
        return "Gua menemui kendala saat menyatukan hasilnya, jadi belum gua anggap selesai. Catatan lokalnya bisa diperiksa tanpa mengulang tugas."
    finally:
        _LOCK.release()


def command(raw_args: str, *, platform: str = "", source=None, **kwargs) -> str:
    del kwargs
    # Help and status reveal plugin metadata. Apply identical authorization to all commands.
    try:
        if not _authorized(platform, source):
            return "Akses ini cuma buat DM Telegram owner atau sesi lokal yang sah."
    except BridgeError:
        return "Akses XYN belum dikonfigurasi dengan benar. Gua nggak akan menjalankan tugas tanpa otorisasi."
    raw = raw_args.strip() if isinstance(raw_args, str) else ""
    if raw in {"", "help"}:
        return "Tulis /xyn diikuti tugas lu. Gua yang pilih siapa perlu turun tangan, Rinne yang periksa hasilnya. Sekarang kita fokus ke analisis dan rencana dulu, bukan mengubah file atau sistem."
    if raw == "status":
        return "Gua siap. Kasih tugasnya ke gua; kalau perlu spesialis, gua yang atur. Rinne bakal memeriksa hasil mereka sebelum gua menyampaikan kesimpulan ke lu."
    return _execute(raw, platform=platform, source=source)


def tool_handler(args: dict, **kwargs) -> str:
    """Model-facing tool; transport authorization is also enforced for LLM calls.

    On older Hermes, we read its task-local session ContextVars when present. If
    a tool callback has no authenticated session context, it fails closed.
    """
    if not isinstance(args, dict):
        return json.dumps({"status": "BLOCKED", "reason": "Invalid args"})
    task = args.get("task")
    result = _execute(task, platform=kwargs.get("platform"), source=kwargs.get("source"), machine_meta=True)
    return json.dumps({"result": result, "mode": "DIRECT_PROFILE" if "XYN_STATUS=COMPLETED | EXECUTION=DIRECT_PROFILE" in result else "UNAVAILABLE"}, ensure_ascii=False)


_TOOL_SCHEMA = {
    "name": "xyn_delegate",
    "description": (
        "For a specialist-owned read-only request, dispatch actual XYN specialist profiles and "
        "independent Rinne QA via guarded external DIRECT_PROFILE subprocesses; not native Hermes delegation. "
        "Use only for authorized owner requests. Never for changes, deployment or secret retrieval. "
        "Call once per task and report exact returned status."
    ),
    "parameters": {
        "type": "object",
        "properties": {"task": {"type": "string", "description": "Owner's read-only specialist task (max 2400 chars)"}},
        "required": ["task"],
    },
}


def register(ctx):
    ctx.register_command(
        "xyn", handler=command, description="XYN specialist orchestration with mandatory QA", args_hint="<read-only task>"
    )
    ctx.register_tool(name="xyn_delegate", toolset="xyn", schema=_TOOL_SCHEMA, handler=tool_handler)
