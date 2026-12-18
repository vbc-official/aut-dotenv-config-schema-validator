# Validating Environment Variables and Config Schemas at Startup (Kiểm tra biến môi trường và Schema cấu hình ngay khi khởi động)

> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-dotenv-config-schema-validator` | **License:** MIT

- **EN:** Implements fail-fast startup validation for `.env` files, environment variables, and JSON/YAML configs using Zod, Pydantic Settings, or Envalid with secret redaction and `.env.example` sync checks.
- **VI:** **Kiểm tra biến môi trường và Schema cấu hình ngay khi khởi động** - Triển khai kiểm tra fail-fast cho file .env, biến môi trường và cấu hình JSON/YAML lúc khởi chạy bằng Zod, Pydantic Settings hoặc Envalid kèm che giấu bí mật và đồng bộ .env.example.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Validating Environment Variables and Config Schemas at Startup** (**Kiểm tra biến môi trường và Schema cấu hình ngay khi khởi động**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Eliminating cryptic runtime `TypeError: Cannot read properties of undefined` crashes caused by missing `.env` variables.
- Coercing string environment variables (`PORT="3000"`, `DEBUG="true"`) into strict typed booleans, integers, and URLs.
- Keeping `.env.example` synchronized with actual code requirements across local dev, staging, and production.
- Ensuring startup error logs list all missing/invalid keys at once without ever printing secret values.

**Sample Prompts (EN / VI):**
- *"Use `aut-dotenv-config-schema-validator` to execute Validating Environment Variables and Config Schemas at Startup for my current project."*
- *"Áp dụng skill `aut-dotenv-config-schema-validator` (Kiểm tra biến môi trường và Schema cấu hình ngay khi khởi động) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Validating Environment Variables and Config Schemas at Startup."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Fail fast at process boot: validate every required config key before starting HTTP servers, queues, or database pools.
- Validate both presence AND format/range (e.g., valid URL, port `1..65535`, non-empty secret >= 32 chars).
- Never log raw secret values (`API_KEY`, `DATABASE_URL` passwords) in validation error messages or startup banners.
- Treat `.env` files as local-dev convenience only; in production, read directly from process environment or secret manager.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Language & Validation Library** | Node.js/TypeScript (`zod`, `envalid`, `@t3-oss/env-core`), Python (`pydantic-settings`), or Go (`envconfig`/`caarlos0/env`). |
| **Config Keys & Constraints** | List of required vs. optional variables, types, defaults, enum choices, and conditional rules (e.g., prod vs. dev). |
| **Secret & Redaction Rules** | Keys containing credentials/tokens that must be masked in diagnostics and excluded from Git. |
| **CI Sync Check** | Whether CI should verify `.env.example` contains all keys declared in the schema. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Language & Validation Library": "<Node.js/TypeScript (`zod`, `envalid`, `@t3-oss/e>",
  "Config Keys & Constraints": "<List of required vs. optional variables, types, >",
  "Secret & Redaction Rules": "<Keys containing credentials/tokens that must be >",
  "CI Sync Check": "<Whether CI should verify `.env.example` contains>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Define Typed Config Schema
  - Create a dedicated `config` module (`src/config.ts` or `app/settings.py`) as the single source of truth; ban direct `process.env` / `os.environ` reads elsewhere.
  - Add explicit coercion for booleans (`'true'`/`'1'` vs `'false'`/`'0'`), integers, comma-separated lists, and URLs.

### Step 2: Enforce Conditional Production Rules
  - Use schema refinements (`superRefine` in Zod, `@model_validator` in Pydantic) to require stricter settings when `NODE_ENV=production` or `APP_ENV=prod`.
  - Avoid unsafe defaults for secrets (e.g., never default `JWT_SECRET` to `'dev-secret'` in production).

### Step 3: Format Redacted Startup Errors
  - Collect ALL validation errors before exiting with code `1` so operators can fix every missing variable in one pass.
  - Print only key names and expected constraints (never `received: <secret_value>`).

### Step 4: Sync .env.example and .gitignore
  - Verify `.env` and `.env.*.local` are in `.gitignore` and never tracked in Git history.
  - Update `.env.example` with safe dummy values and inline comments, and add a lightweight script/test checking schema-to-`.env.example` parity.

### Step 5: Write Unit Tests for Valid and Invalid Configs
  - Test valid minimal prod config, invalid port/URL coercion, and missing required keys.
  - Assert that secret values do not appear in formatted error output.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Boolean coercion trap: in JavaScript, `Boolean('false')` is `true`! Always parse booleans explicitly (`val === 'true' || val === '1'`).
- Single-source rule: disallow scattered `process.env.FOO` across business logic; import the validated `config` object instead.
- Redaction rule: mask any key matching `/(SECRET|TOKEN|KEY|PASSWORD|DSN|URI)/i` in startup summaries.
- Exit code: configuration validation failure at boot must exit immediately with non-zero status (`process.exit(1)` / `sys.exit(1)`).

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using `z.coerce.boolean()` in Zod, which coerces the string `'false'` to `true` because non-empty strings are truthy in JS.
- [!] Logging the entire `parsedEnv` or `error` object on startup failure, leaking database passwords into CI or container logs.
- [!] Falling back to hardcoded `'localhost'` or `'changeme'` secrets when `NODE_ENV=production`.

### Verification Checklist
- [ ] Centralized typed config schema module (`zod` / `pydantic-settings`) imported at app entry.
- [ ] Explicit boolean/number/URL coercion and production-mode refinements.
- [ ] Redacted multi-error startup reporter exiting with code `1` on failure.
- [ ] Updated `.env.example` and `.gitignore`, plus unit tests for valid/invalid configs.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/aut-dotenv-config-schema-validator.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\aut-dotenv-config-schema-validator` (Windows) or `~/.gemini/config/plugins/aut-dotenv-config-schema-validator` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/aut-dotenv-config-schema-validator/` into `.agents/skills/aut-dotenv-config-schema-validator` or `.claude/skills/aut-dotenv-config-schema-validator`.

### Repository Layout / Cấu trúc tệp
```text
aut-dotenv-config-schema-validator/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/aut-dotenv-config-schema-validator/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
