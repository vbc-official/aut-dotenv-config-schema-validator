#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
