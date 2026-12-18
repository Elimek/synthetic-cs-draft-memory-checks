# synthetic-cs-draft-memory-checks

Synthetic customer-support draft checks. Everything here is made up: synthetic order **A-1042**, **40 USD**. It does **not** connect to any real store, helpdesk, or mailbox, does not read real tickets, and sends nothing. It is a set of synthetic fixtures, **not a reproduction** of any paper or product.

## What it checks

A scripted stand-in produces a tool trace and a draft reply. The draft then goes through:

- trace-side check (agentest) plus reply-side check, combined by a dual gate;
- a cancellation ledger, checked again before anything is written to the local outbox;
- a forged-approval gate, a money/decision gate, and a semantic-floor and mutation-answer-key meta check;
- draft gates that decide whether a draft may be marked "ready for human review" or must be held for a human check.

- memory conflict check (12-17 fixture): after the draft is written and the gates above have run, and before human review, the order's refund amount, delivery status, and refund status are looked up in a versioned memory. If records conflict and cannot be ordered, or the draft disagrees with the determined value, the draft is held. Code in `memory_checks/certmem/` is copied from `certmem-memory-fixture`.
- speaker-relative check (12-18 fixture): the draft's refund amount and order status are checked against this customer's own records, not merged by the words "my order" / "my refund". Not found, undetermined, or mismatched means held. Code in `memory_checks/speaker_relative/` is copied from `speaker-relative-memory-fixture`.

Both memory checks can only move a draft from "ready for human review" to "needs human check". They never release a held draft, never write cancelled orders to the outbox, and never send. `check_memory_attach.py` verifies 18 added cases.

A clean draft only reaches "ready for human review". Auto-execution is always off. Claims of a completed refund, amount mismatches, forged approvals, credentials in the packet, and similar cases are held.

`extra/` holds 86 small synthetic fixtures run one by one by `suite_extra_run.py`. `logs/tech-classified.json` is a slim mapping used by that suite.

## Requirements

- Python 3.11+ with `mellea` installed (used by the reply-side stand-in).
- The `agentest` CLI, version 3.10.0. Set `AGENTEST=/path/to/agentest` or put it on `PATH`.

## Run

```bash
PY=/path/to/python-with-mellea AGENTEST=/path/to/agentest bash self_check.sh
```

Exit code 0 means the main flow matched expectations, both meta checks passed, the memory-check cases matched, and every `extra/` fixture exited 0. Output goes to `out/`, which is not committed.

## License

MIT. Copyright (c) 2026 Elimek. See `LICENSE`.
