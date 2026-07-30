# Pangu Audit Package v1

盘古输出 JSON 对象，供人工审批和达尔文执行。

```json
{
  "schema": "pangu_audit_package_v1",
  "audit_id": "2026-07-monthly",
  "audit_mode": "monthly_delta",
  "created_at": "2026-07-30T12:00:00+08:00",
  "target": {
    "name": "darwin-skill",
    "path": "/absolute/path/SKILL.md",
    "sha256": "64 lowercase hex characters"
  },
  "scope": ["dimensions", "weights", "validation"],
  "sources": [
    {
      "source_id": "source-1",
      "publisher": "Publisher",
      "title": "Title",
      "url": "https://example.com",
      "version": "version or n/a",
      "published_at": "YYYY-MM-DD",
      "checked_at": "YYYY-MM-DD",
      "status": "effective",
      "jurisdiction": "global or named jurisdiction",
      "source_tier": "A"
    }
  ],
  "findings": [
    {
      "finding_id": "finding-1",
      "kind": "gap",
      "summary": "A testable gap",
      "source_ids": ["source-1"],
      "confidence": "high"
    }
  ],
  "proposals": [
    {
      "proposal_id": "proposal-1",
      "action": "add",
      "target_dimension": "dimension name",
      "rationale": "Why this change is needed",
      "finding_ids": ["finding-1"],
      "test_plan": {
        "positive": "Expected pass case",
        "negative": "Expected fail case",
        "boundary": "Ambiguous edge case"
      },
      "regression_risks": ["risk"],
      "migration": "One-variable-at-a-time migration"
    }
  ],
  "counterevidence": [],
  "decision": "proposed",
  "human_gate": {
    "required": true,
    "approved_by": null,
    "approved_at": null
  },
  "next_action": "human_review"
}
```

允许的审计模式：`monthly_delta`、`quarterly_full`、`event_driven`、`manual`。

允许的建议动作：`keep`、`add`、`merge`、`remove`、`reweight`、`rewrite_test`。

批准前：

- `decision` 必须为 `proposed` 或 `needs_review`；
- `human_gate.required` 必须为 `true`；
- `approved_by` 和 `approved_at` 必须为空；
- `next_action` 必须为 `human_review`。

批准由宿主或人工流程记录，盘古不得自填批准人。
