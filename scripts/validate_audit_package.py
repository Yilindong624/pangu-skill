#!/usr/bin/env python3
"""Validate a proposed pangu_audit_package_v1 before human review."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


AUDIT_MODES = {"monthly_delta", "quarterly_full", "event_driven", "manual"}
ACTIONS = {"keep", "add", "merge", "remove", "reweight", "rewrite_test"}
CONFIDENCE = {"high", "medium", "low"}
SOURCE_TIERS = {"A", "B", "C", "D"}
DECISIONS = {"proposed", "needs_review"}


def required_string(obj: dict[str, Any], key: str, errors: list[str], prefix: str = "") -> None:
    if not isinstance(obj.get(key), str) or not obj[key].strip():
        errors.append(f"{prefix}{key} must be a non-empty string")


def validate(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["package must be a JSON object"]
    if data.get("schema") != "pangu_audit_package_v1":
        errors.append("schema must be pangu_audit_package_v1")
    for key in ("audit_id", "created_at"):
        required_string(data, key, errors)
    if data.get("audit_mode") not in AUDIT_MODES:
        errors.append(f"audit_mode must be one of {sorted(AUDIT_MODES)}")

    target = data.get("target")
    if not isinstance(target, dict):
        errors.append("target must be an object")
    else:
        for key in ("name", "path"):
            required_string(target, key, errors, "target.")
        if not re.fullmatch(r"[0-9a-f]{64}", str(target.get("sha256", ""))):
            errors.append("target.sha256 must be 64 lowercase hex characters")

    sources = data.get("sources")
    source_ids: set[str] = set()
    if not isinstance(sources, list):
        errors.append("sources must be a list")
        sources = []
    for index, source in enumerate(sources):
        prefix = f"sources[{index}]."
        if not isinstance(source, dict):
            errors.append(f"sources[{index}] must be an object")
            continue
        for key in ("source_id", "publisher", "title", "url", "checked_at", "status", "jurisdiction"):
            required_string(source, key, errors, prefix)
        if source.get("source_tier") not in SOURCE_TIERS:
            errors.append(f"{prefix}source_tier must be one of {sorted(SOURCE_TIERS)}")
        if isinstance(source.get("source_id"), str):
            source_ids.add(source["source_id"])

    findings = data.get("findings")
    finding_ids: set[str] = set()
    if not isinstance(findings, list):
        errors.append("findings must be a list")
        findings = []
    for index, finding in enumerate(findings):
        prefix = f"findings[{index}]."
        if not isinstance(finding, dict):
            errors.append(f"findings[{index}] must be an object")
            continue
        for key in ("finding_id", "kind", "summary"):
            required_string(finding, key, errors, prefix)
        if finding.get("confidence") not in CONFIDENCE:
            errors.append(f"{prefix}confidence must be one of {sorted(CONFIDENCE)}")
        refs = finding.get("source_ids", [])
        if not isinstance(refs, list) or any(ref not in source_ids for ref in refs):
            errors.append(f"{prefix}source_ids must reference declared sources")
        if isinstance(finding.get("finding_id"), str):
            finding_ids.add(finding["finding_id"])

    proposals = data.get("proposals")
    if not isinstance(proposals, list):
        errors.append("proposals must be a list")
        proposals = []
    for index, proposal in enumerate(proposals):
        prefix = f"proposals[{index}]."
        if not isinstance(proposal, dict):
            errors.append(f"proposals[{index}] must be an object")
            continue
        for key in ("proposal_id", "target_dimension", "rationale", "migration"):
            required_string(proposal, key, errors, prefix)
        if proposal.get("action") not in ACTIONS:
            errors.append(f"{prefix}action must be one of {sorted(ACTIONS)}")
        refs = proposal.get("finding_ids", [])
        if not isinstance(refs, list) or not refs or any(ref not in finding_ids for ref in refs):
            errors.append(f"{prefix}finding_ids must reference at least one finding")
        test_plan = proposal.get("test_plan")
        if not isinstance(test_plan, dict):
            errors.append(f"{prefix}test_plan must be an object")
        else:
            for key in ("positive", "negative", "boundary"):
                required_string(test_plan, key, errors, f"{prefix}test_plan.")
        if not isinstance(proposal.get("regression_risks"), list):
            errors.append(f"{prefix}regression_risks must be a list")

    if data.get("decision") not in DECISIONS:
        errors.append(f"decision must be one of {sorted(DECISIONS)} before approval")
    gate = data.get("human_gate")
    if not isinstance(gate, dict):
        errors.append("human_gate must be an object")
    else:
        if gate.get("required") is not True:
            errors.append("human_gate.required must be true")
        if gate.get("approved_by") is not None or gate.get("approved_at") is not None:
            errors.append("approval fields must be null in a proposed package")
    if data.get("next_action") != "human_review":
        errors.append("next_action must be human_review")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.package.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}")
        return 1
    errors = validate(data)
    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print("PASS: proposed audit package is ready for human review")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
