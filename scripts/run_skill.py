#!/usr/bin/env python3
"""Python runner and input validator for aut-dotenv-config-schema-validator."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "248",
  "slug": "aut-dotenv-config-schema-validator",
  "title": "Validating Environment Variables and Config Schemas at Startup",
  "description": "Implements fail-fast startup validation for `.env` files, environment variables, and JSON/YAML configs using Zod, Pydantic Settings, or Envalid with secret redaction and `.env.example` sync checks.",
  "category": "Workflow Automation & Scripting",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Language & Validation Library",
      "detail": "Node.js/TypeScript (`zod`, `envalid`, `@t3-oss/env-core`), Python (`pydantic-settings`), or Go (`envconfig`/`caarlos0/env`)."
    },
    {
      "field": "Config Keys & Constraints",
      "detail": "List of required vs. optional variables, types, defaults, enum choices, and conditional rules (e.g., prod vs. dev)."
    },
    {
      "field": "Secret & Redaction Rules",
      "detail": "Keys containing credentials/tokens that must be masked in diagnostics and excluded from Git."
    },
    {
      "field": "CI Sync Check",
      "detail": "Whether CI should verify `.env.example` contains all keys declared in the schema."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Define Typed Config Schema",
      "actions": [
        "Create a dedicated `config` module (`src/config.ts` or `app/settings.py`) as the single source of truth; ban direct `process.env` / `os.environ` reads elsewhere.",
        "Add explicit coercion for booleans (`'true'`/`'1'` vs `'false'`/`'0'`), integers, comma-separated lists, and URLs."
      ]
    },
    {
      "stepTitle": "Enforce Conditional Production Rules",
      "actions": [
        "Use schema refinements (`superRefine` in Zod, `@model_validator` in Pydantic) to require stricter settings when `NODE_ENV=production` or `APP_ENV=prod`.",
        "Avoid unsafe defaults for secrets (e.g., never default `JWT_SECRET` to `'dev-secret'` in production)."
      ]
    },
    {
      "stepTitle": "Format Redacted Startup Errors",
      "actions": [
        "Collect ALL validation errors before exiting with code `1` so operators can fix every missing variable in one pass.",
        "Print only key names and expected constraints (never `received: <secret_value>`)."
      ]
    },
    {
      "stepTitle": "Sync .env.example and .gitignore",
      "actions": [
        "Verify `.env` and `.env.*.local` are in `.gitignore` and never tracked in Git history.",
        "Update `.env.example` with safe dummy values and inline comments, and add a lightweight script/test checking schema-to-`.env.example` parity."
      ]
    },
    {
      "stepTitle": "Write Unit Tests for Valid and Invalid Configs",
      "actions": [
        "Test valid minimal prod config, invalid port/URL coercion, and missing required keys.",
        "Assert that secret values do not appear in formatted error output."
      ]
    }
  ],
  "rules": [
    "Boolean coercion trap: in JavaScript, `Boolean('false')` is `true`! Always parse booleans explicitly (`val === 'true' || val === '1'`).",
    "Single-source rule: disallow scattered `process.env.FOO` across business logic; import the validated `config` object instead.",
    "Redaction rule: mask any key matching `/(SECRET|TOKEN|KEY|PASSWORD|DSN|URI)/i` in startup summaries.",
    "Exit code: configuration validation failure at boot must exit immediately with non-zero status (`process.exit(1)` / `sys.exit(1)`)."
  ],
  "pitfalls": [
    "Using `z.coerce.boolean()` in Zod, which coerces the string `'false'` to `true` because non-empty strings are truthy in JS.",
    "Logging the entire `parsedEnv` or `error` object on startup failure, leaking database passwords into CI or container logs.",
    "Falling back to hardcoded `'localhost'` or `'changeme'` secrets when `NODE_ENV=production`."
  ],
  "checklist": [
    "Centralized typed config schema module (`zod` / `pydantic-settings`) imported at app entry.",
    "Explicit boolean/number/URL coercion and production-mode refinements.",
    "Redacted multi-error startup reporter exiting with code `1` on failure.",
    "Updated `.env.example` and `.gitignore`, plus unit tests for valid/invalid configs."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
