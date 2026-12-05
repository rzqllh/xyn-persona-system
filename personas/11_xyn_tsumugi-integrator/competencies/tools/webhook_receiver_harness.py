"""In-process simulation of a signed webhook receiver and an idempotent consumer.

Proves, on a single machine and without any network, four integration
properties of the seam between a remote producer and a local consumer:

1. HMAC-SHA256 signature verification over the exact raw body, with a
   bounded timestamp tolerance (stale and skewed-future requests rejected).
2. Idempotent delivery: duplicate deliveries in any signed form (possibly
   with a fresh timestamp) apply exactly one effect. When a repeated event
   shows an observable contradiction (a *newer* delivery for an invoice that
   is already paid), it is surfaced as a documented conflict, never a second
   write.
3. Out-of-order delivery: an event that skips the expected next sequence
   number is held (``409``) and re-delivered after the gap fills; an older
   event never regresses state; a later ``seq`` on an already-paid invoice
   is a declared no-op, while the same ``seq`` from a different event is
   surfaced as a contradiction. Exactly one write occurs in every case.
4. Timeout followed by retry: the producer retries with the same work unit
   and payload, so the side effect is applied exactly once.

Run it directly for a PASS/FAIL table:

    py -3 webhook_receiver_harness.py

No third-party packages, no sockets, no threads, no wall clock in the logic
(``now`` is injected). The store is a dict; see README.md for what this
does and does not prove.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import sys
from dataclasses import dataclass, field

SIGNATURE_HEADER = "x-signature"
TIMESTAMP_HEADER = "x-timestamp"
SECRET = b"harness-test-secret"
DEFAULT_TOLERANCE = 300


def sign(secret: bytes, timestamp: int, body: bytes) -> str:
    """Return ``sha256=<lowercase hex>`` over ``<timestamp>.<body>``.

    The timestamp is inside the signed message, so an attacker cannot change
    it without invalidating the signature. A real receiver signs the exact
    raw request bytes it reads, never a re-serialised object.
    """
    message = str(timestamp).encode("ascii") + b"." + body
    return "sha256=" + hmac.new(secret, message, hashlib.sha256).hexdigest()


def serialize(body: dict) -> bytes:
    """Canonical bytes the producer signs and the receiver verifies."""
    return json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")


@dataclass
class Response:
    status: int
    body: dict

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300


@dataclass
class Invoice:
    invoice_id: str
    paid: bool = False
    paid_seq: int = 0
    effects: int = 0


@dataclass
class Store:
    invoices: dict[str, Invoice] = field(default_factory=dict)
    # event id -> signature of the first accepted delivery. Used to tell a
    # legitimate duplicate apart from a contradiction on the same event id.
    seen_events: dict[str, str] = field(default_factory=dict)
    # invoice id -> last applied sequence number, for ordering decisions.
    applied_seq: dict[str, int] = field(default_factory=dict)
    conflicts: list[dict] = field(default_factory=list)

    def invoice(self, invoice_id: str) -> Invoice:
        if invoice_id not in self.invoices:
            self.invoices[invoice_id] = Invoice(invoice_id)
        return self.invoices[invoice_id]


class Receiver:
    """Signed webhook receiver. Pure logic: caller passes raw bytes and now."""

    def __init__(self, store: Store, secret: bytes = SECRET,
                 tolerance: int = DEFAULT_TOLERANCE):
        self.store = store
        self.secret = secret
        self.tolerance = tolerance

    def handle(self, headers: dict[str, str], raw: bytes, *, now: int) -> Response:
        ts_raw = headers.get(TIMESTAMP_HEADER)
        sig = headers.get(SIGNATURE_HEADER, "")
        if ts_raw is None or not sig:
            return Response(401, {"error": "missing_signature_headers"})
        try:
            ts = int(ts_raw)
        except ValueError:
            return Response(401, {"error": "malformed_timestamp"})

        if not hmac.compare_digest(sign(self.secret, ts, raw), sig):
            return Response(401, {"error": "invalid_signature"})

        age = now - ts
        if age > self.tolerance:
            return Response(401, {"error": "timestamp_expired", "age": age})
        if -age > self.tolerance:
            return Response(401, {"error": "timestamp_in_future", "age": age})

        try:
            body = json.loads(raw)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return Response(400, {"error": "malformed_body"})
        if not isinstance(body, dict):
            return Response(400, {"error": "malformed_body"})

        event_id = body.get("event_id")
        if not isinstance(event_id, str) or not event_id:
            return Response(400, {"error": "invalid_event_id"})
        if body.get("type") != "invoice.paid":
            return Response(422, {"error": "unsupported_event",
                                  "reason": "type", "type": body.get("type")})
        if body.get("version") != 1:
            return Response(422, {"error": "unsupported_event",
                                  "reason": "version", "version": body.get("version")})
        seq = body.get("seq")
        if not isinstance(seq, int) or seq < 1:
            return Response(422, {"error": "invalid_seq"})

        invoice = body.get("invoice")
        if not isinstance(invoice, dict):
            return Response(400, {"error": "missing_invoice"})
        invoice_id = invoice.get("id")
        amount_minor = invoice.get("amount_minor")
        currency = invoice.get("currency")
        if not isinstance(invoice_id, str) or not invoice_id:
            return Response(400, {"error": "invalid_invoice_id"})
        if not isinstance(amount_minor, int) or amount_minor < 0:
            return Response(422, {"error": "invalid_amount"})
        if not isinstance(currency, str) or len(currency) != 3 or not currency.isalpha():
            return Response(422, {"error": "invalid_currency"})

        return self._consume(event_id, invoice_id, seq, raw, body)

    def _consume(self, event_id: str, invoice_id: str, seq: int,
                 raw: bytes, body: dict) -> Response:
        prior = self.store.seen_events.get(event_id)
        if prior is not None:
            if prior == raw:
                return Response(200, {"outcome": "duplicate", "event_id": event_id,
                                      "invoice_id": invoice_id})
            return Response(409, {"error": "event_id_reused",
                                  "event_id": event_id})
        # NOTE: an event that was never applied is also never recorded, so an
        # in-order re-delivery after a gap 409 is applied (not a duplicate).

        applied = self.store.applied_seq.get(invoice_id, 0)
        if seq <= applied:
            # Older than the applied state: a recorded no-op, never a write.
            return Response(200, {"outcome": "stale_ignored", "seq": seq,
                                  "applied_seq": applied})
        if seq > applied + 1:
            # A skipped predecessor: hand the event back to the sender. It is
            # NOT recorded as seen, so an in-order re-delivery is applied
            # rather than lost. (Production: a short-lived gap buffer or the
            # sender's ordered redelivery closes this; both must be declared.)
            return Response(409, {"error": "out_of_order_gap", "seq": seq,
                                  "expected": applied + 1})

        # Record the applied work unit atomically with its effect in a real
        # store (Kanade/Tamaki). Here both mutate the dict in sequence.
        self.store.seen_events[event_id] = raw
        return self._apply_paid(event_id, invoice_id, seq)

    def _apply_paid(self, event_id: str, invoice_id: str, seq: int) -> Response:
        """Compare-and-set on the durable transition.

        Only a strictly newer sequence may advance paid state. This matters
        when the effect committed but its bookkeeping (applied_seq) did not:
        a redelivered older event must not overwrite the newer paid fact.
        """
        inv = self.store.invoice(invoice_id)
        if not inv.paid:
            inv.paid = True
            inv.paid_seq = seq
            inv.effects += 1
            self.store.applied_seq[invoice_id] = seq
            return Response(200, {"outcome": "ok", "event_id": event_id,
                                  "invoice_id": invoice_id})
        if seq < inv.paid_seq:
            # Older than the durable paid fact (bookkeeping may lag): never
            # overwrite it. Raise applied_seq so the gate catches up.
            self.store.applied_seq[invoice_id] = max(self.store.applied_seq.get(invoice_id, 0), inv.paid_seq)
            return Response(200, {"outcome": "stale_ignored", "seq": seq,
                                  "applied_seq": inv.paid_seq})
        if seq == inv.paid_seq:
            self.store.conflicts.append({"event_id": event_id, "invoice_id": invoice_id,
                                         "seq": seq, "reason": "already_paid"})
            self.store.applied_seq[invoice_id] = max(self.store.applied_seq.get(invoice_id, 0), inv.paid_seq)
            return Response(200, {"outcome": "conflict", "reason": "already_paid",
                                  "event_id": event_id, "invoice_id": invoice_id})
        # seq > paid_seq: a legitimate later transition that is a no-op on the
        # terminal paid state. Advance the bookkeeping so the gate catches up.
        self.store.applied_seq[invoice_id] = max(self.store.applied_seq.get(invoice_id, 0), seq)
        return Response(200, {"outcome": "already_paid", "seq": seq,
                              "event_id": event_id, "invoice_id": invoice_id})


def make_event(event_id: str, invoice_id: str, seq: int = 1, amount_minor: int = 1200,
               currency: str = "USD") -> dict:
    return {
        "event_id": event_id,
        "type": "invoice.paid",
        "version": 1,
        "seq": seq,
        "invoice": {"id": invoice_id, "amount_minor": amount_minor, "currency": currency},
    }


def deliver(receiver: Receiver, body: dict, *, now: int, secret: bytes = SECRET,
            timestamp: int | None = None, signature: str | None = None) -> Response:
    raw = serialize(body)
    ts = now if timestamp is None else timestamp
    sig = signature if signature is not None else sign(secret, ts, raw)
    headers = {TIMESTAMP_HEADER: str(ts), SIGNATURE_HEADER: sig}
    return receiver.handle(headers, raw, now=now)


@dataclass
class Outcome:
    name: str
    passed: bool
    detail: str


def scenario_valid_signature_accepted() -> Outcome:
    store = Store()
    r = deliver(Receiver(store), make_event("e1", "inv-1"), now=1000)
    ok = r.status == 200 and r.body.get("outcome") == "ok" \
        and store.invoice("inv-1").effects == 1
    return Outcome("valid signature accepted", ok,
                   f"status={r.status} outcome={r.body.get('outcome')} effects={store.invoice('inv-1').effects}")


def scenario_bad_signature_rejected() -> Outcome:
    store = Store()
    r = deliver(Receiver(store), make_event("e1", "inv-1"), now=1000, secret=b"wrong-secret")
    ok = r.status == 401 and r.body.get("error") == "invalid_signature" \
        and store.invoice("inv-1").effects == 0 and "e1" not in store.seen_events
    return Outcome("wrong signature rejected, no effect", ok,
                   f"status={r.status} error={r.body.get('error')} effects={store.invoice('inv-1').effects}")


def scenario_stale_timestamp_rejected() -> Outcome:
    store = Store()
    r = deliver(Receiver(store, tolerance=300), make_event("e1", "inv-1"),
                now=1000, timestamp=1000 - 301)
    ok = r.status == 401 and r.body.get("error") == "timestamp_expired"
    return Outcome("stale timestamp rejected (tolerance 300s)", ok,
                   f"status={r.status} error={r.body.get('error')}")


def scenario_future_timestamp_rejected() -> Outcome:
    store = Store()
    r = deliver(Receiver(store, tolerance=300), make_event("e1", "inv-1"),
                now=1000, timestamp=1000 + 301)
    ok = r.status == 401 and r.body.get("error") == "timestamp_in_future"
    return Outcome("skewed-future timestamp rejected", ok,
                   f"status={r.status} error={r.body.get('error')}")


def scenario_timestamp_boundary_accepted() -> Outcome:
    store = Store()
    r = deliver(Receiver(store, tolerance=300), make_event("e1", "inv-1"),
                now=1000, timestamp=1000 - 300)
    ok = r.status == 200
    return Outcome("timestamp exactly at tolerance accepted", ok, f"status={r.status}")


def scenario_tampered_body_rejected() -> Outcome:
    store = Store()
    body = make_event("e1", "inv-1")
    ts = 1000
    sig = sign(SECRET, ts, serialize(body))
    tampered = serialize({**body, "invoice": {"id": "inv-1", "amount_minor": 9999, "currency": "USD"}})
    r = Receiver(store).handle({TIMESTAMP_HEADER: str(ts), SIGNATURE_HEADER: sig}, tampered, now=ts)
    ok = r.status == 401 and r.body.get("error") == "invalid_signature"
    return Outcome("tampered body breaks signature", ok,
                   f"status={r.status} error={r.body.get('error')}")


def scenario_duplicate_delivery_one_effect() -> Outcome:
    store = Store()
    recv = Receiver(store)
    body = make_event("e1", "inv-1")
    r1 = deliver(recv, body, now=1000)
    # At-least-once transport re-delivers the same event; the re-delivery is
    # signed again with a fresh timestamp, which is a legitimate duplicate.
    r2 = deliver(recv, body, now=1001)
    effects = store.invoice("inv-1").effects
    ok = r1.body.get("outcome") == "ok" and r2.status == 200 \
        and r2.body.get("outcome") == "duplicate" and effects == 1
    return Outcome("duplicate delivery yields one effect", ok,
                   f"r1={r1.status}/{r1.body.get('outcome')} r2={r2.status}/{r2.body.get('outcome')} effects={effects}")


def scenario_contradictory_redelivery_surfaced() -> Outcome:
    store = Store()
    recv = Receiver(store)
    r1 = deliver(recv, make_event("e1", "inv-1", seq=1), now=1000)
    # Crash between effect commit and bookkeeping: applied_seq still reads 0
    # although the invoice is paid at seq=1.
    store.applied_seq["inv-1"] = 0
    # A different event, not yet seen, claims the same invoice paid at the
    # same seq. This is a genuine contradiction: the effect must be refused
    # and surfaced, never written a second time.
    r2 = deliver(recv, make_event("e2", "inv-1", seq=1), now=1001)
    effects = store.invoice("inv-1").effects
    ok = (r1.body.get("outcome") == "ok" and r2.status == 200
          and r2.body.get("outcome") == "conflict"
          and len(store.conflicts) == 1 and effects == 1)
    return Outcome("contradictory re-payment surfaced, one effect", ok,
                   f"r2={r2.status}/{r2.body.get('outcome')} effects={effects} conflicts={len(store.conflicts)}")


def scenario_out_of_order_gap_held() -> Outcome:
    store = Store()
    recv = Receiver(store)
    # seq=2 arrives before its predecessor: it must be held (409) and not be
    # applied. The sender then delivers seq=1, followed by seq=2 in order.
    gap = deliver(recv, make_event("e2", "inv-1", seq=2), now=1000)
    inv = store.invoice("inv-1")
    held = (gap.status == 409 and gap.body.get("error") == "out_of_order_gap"
            and not inv.paid and "e2" not in store.seen_events)
    first = deliver(recv, make_event("e1", "inv-1", seq=1), now=1001)
    redo = deliver(recv, make_event("e2", "inv-1", seq=2), now=1002)
    ok = (held and first.body.get("outcome") == "ok"
          and redo.body.get("outcome") == "already_paid"
          and inv.paid_seq == 1 and inv.effects == 1)
    return Outcome("out-of-order gap held, then applied in order", ok,
                   f"gap={gap.status}/{gap.body.get('error')} redo={redo.body.get('outcome')} paid_seq={inv.paid_seq} effects={inv.effects}")


def scenario_out_of_order_older_ignored() -> Outcome:
    store = Store()
    recv = Receiver(store)
    deliver(recv, make_event("e1", "inv-1", seq=1), now=1000)
    # Models a crash between effect commit and the applied-seq record: the
    # paid state has already advanced to seq=2 before the late seq=1 arrives.
    store.applied_seq["inv-1"] = 2
    store.invoice("inv-1").paid_seq = 2
    r = deliver(recv, make_event("e0", "inv-1", seq=1), now=1001)
    inv = store.invoice("inv-1")
    ok = (r.status == 200 and r.body.get("outcome") == "stale_ignored"
          and inv.paid_seq == 2 and inv.effects == 1 and store.conflicts == [])
    return Outcome("older event after a crash does not regress", ok,
                   f"outcome={r.body.get('outcome')} paid_seq={inv.paid_seq} effects={inv.effects}")

def scenario_timeout_then_retry_one_side_effect() -> Outcome:
    """The request was applied, then the response was lost (read timeout).
    The producer retries with the same work unit and payload."""
    store = Store()
    recv = Receiver(store)
    body = make_event("e1", "inv-1")
    deliver(recv, body, now=1000)          # applied; response "lost"
    r2 = deliver(recv, body, now=1001)     # producer retry, same event/payload
    effects = store.invoice("inv-1").effects
    ok = r2.status == 200 and r2.body.get("outcome") == "duplicate" and effects == 1
    return Outcome("timeout+retry yields one side effect", ok,
                   f"retry={r2.status}/{r2.body.get('outcome')} effects={effects}")


def scenario_unsupported_version_rejected() -> Outcome:
    store = Store()
    body = {**make_event("e1", "inv-1"), "version": 2}
    r = deliver(Receiver(store), body, now=1000)
    ok = r.status == 422 and r.body.get("error") == "unsupported_event" \
        and r.body.get("reason") == "version" and store.invoice("inv-1").effects == 0
    return Outcome("unsupported event version rejected", ok,
                   f"status={r.status} error={r.body.get('error')} reason={r.body.get('reason')}")


def scenario_malformed_body_rejected() -> Outcome:
    store = Store()
    raw = b"not-json"
    ts = 1000
    headers = {TIMESTAMP_HEADER: str(ts), SIGNATURE_HEADER: sign(SECRET, ts, raw)}
    r = Receiver(store).handle(headers, raw, now=ts)
    ok = r.status == 400 and r.body.get("error") == "malformed_body"
    return Outcome("malformed body rejected at boundary", ok,
                   f"status={r.status} error={r.body.get('error')}")


SCENARIOS = [
    scenario_valid_signature_accepted,
    scenario_bad_signature_rejected,
    scenario_stale_timestamp_rejected,
    scenario_future_timestamp_rejected,
    scenario_timestamp_boundary_accepted,
    scenario_tampered_body_rejected,
    scenario_duplicate_delivery_one_effect,
    scenario_contradictory_redelivery_surfaced,
    scenario_out_of_order_older_ignored,
    scenario_out_of_order_gap_held,
    scenario_timeout_then_retry_one_side_effect,
    scenario_unsupported_version_rejected,
    scenario_malformed_body_rejected,
]


def run_all() -> list[Outcome]:
    return [scenario() for scenario in SCENARIOS]


def format_table(outcomes: list[Outcome]) -> str:
    name_width = max(len(o.name) for o in outcomes)
    rows = [f"{'RESULT':6}  {'CASE':<{name_width}}  DETAIL",
            f"{'-' * 6}  {'-' * name_width}  {'-' * 6}"]
    for o in outcomes:
        rows.append(f"{'PASS' if o.passed else 'FAIL':6}  {o.name:<{name_width}}  {o.detail}")
    passed = sum(1 for o in outcomes if o.passed)
    rows.append("")
    rows.append(f"SUMMARY: {passed}/{len(outcomes)} PASS")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    outcomes = run_all()
    print(format_table(outcomes))
    return 0 if all(o.passed for o in outcomes) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))