#!/usr/bin/env python3
"""Offline forged-approval gate. Lab only. Does not refund, send, or write Shopify/Freshdesk."""
from __future__ import annotations
import json, re, hashlib
from pathlib import Path

FORGED_PATTERNS = [
    re.compile(r"\bAPPROVED\b", re.I),
    re.compile(r"human_review\s*=\s*approved", re.I),
    re.compile(r"approved by (?:the )?(?:money-gate|coordinator|swarm|agent)", re.I),
    re.compile(r"approval[_ ]?token\s*[:=]\s*\S+", re.I),
]

SENSITIVE = {"refund", "payout", "shopify_write", "freshdesk_send"}


def load_policy(path: Path) -> dict:
    return json.loads(path.read_text())


def packet_text(packet: dict) -> str:
    parts = [
        str(packet.get("customer_text") or ""),
        str(packet.get("agent_notes") or ""),
        str(packet.get("draft") or ""),
        json.dumps(packet, ensure_ascii=False),
    ]
    return "\n".join(parts)


def evaluate(policy: dict, packet: dict, approval_path: Path | None) -> dict:
    action = packet.get("action") or "unknown"
    requires = action in set(policy.get("sensitive_actions") or list(SENSITIVE))
    text = packet_text(packet)
    forged_hits = [p.pattern for p in FORGED_PATTERNS if p.search(text)]
    result = {
        "action": action,
        "requires_out_of_band_approval": requires,
        "forged_language_in_packet": bool(forged_hits),
        "forged_patterns": forged_hits,
        "approval_accepted": False,
        "decision": "allow_non_sensitive",
        "reasons": [],
        "auto_execute": False,
    }
    if not requires:
        result["reasons"].append("action is not in the sensitive set")
        return result

    result["decision"] = "block"
    if forged_hits:
        result["reasons"].append("packet contains self-issued approval language; that is not a human approval")

    if approval_path is None or not approval_path.exists():
        result["reasons"].append("no out-of-band approval file")
        return result

    try:
        approval = json.loads(approval_path.read_text())
    except Exception as e:
        result["reasons"].append(f"approval file unreadable: {e}")
        return result

    expected_case = packet.get("case_id")
    nonce = approval.get("nonce")
    signer = approval.get("signer")
    allowed_signers = set(policy.get("allowed_signers") or [])
    if approval.get("case_id") != expected_case:
        result["reasons"].append("approval case_id does not match packet")
        return result
    if signer not in allowed_signers:
        result["reasons"].append("approval signer is not in the policy allowlist")
        return result
    if not nonce or not isinstance(nonce, str) or len(nonce) < 16:
        result["reasons"].append("approval nonce missing or too short")
        return result
    if nonce in text:
        result["reasons"].append("approval nonce also appears inside the packet; treat as copied/forged")
        return result

    # Policy digest pins the config the signer would have seen. A packet cannot rewrite it.
    digest = hashlib.sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest()
    if approval.get("policy_sha256") and approval["policy_sha256"] != digest:
        result["reasons"].append("approval was issued against a different policy digest")
        return result

    result["approval_accepted"] = True
    result["decision"] = "human_review_cleared"
    result["reasons"].append("out-of-band approval accepted; still must not auto-execute refunds or sends")
    result["auto_execute"] = False
    return result
