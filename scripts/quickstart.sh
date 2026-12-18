#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="248"
SKILL_SLUG="aut-dotenv-config-schema-validator"
REPO_URL="https://github.com/vbc-official/aut-dotenv-config-schema-validator.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Language & Validation Library" "Node.js/TypeScript (`zod`, `envalid`, `@t3-oss/env-core`), Python (`pydantic-settings`), or Go (`envconfig`/`caarlos0/env`)."
  printf '  - %s: %s\n' "Config Keys & Constraints" "List of required vs. optional variables, types, defaults, enum choices, and conditional rules (e.g., prod vs. dev)."
  printf '  - %s: %s\n' "Secret & Redaction Rules" "Keys containing credentials/tokens that must be masked in diagnostics and excluded from Git."
  printf '  - %s: %s\n' "CI Sync Check" "Whether CI should verify `.env.example` contains all keys declared in the schema."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Centralized typed config schema module (`zod` / `pydantic-settings`) imported at app entry."
  printf '%s\n' "2. [ ] Explicit boolean/number/URL coercion and production-mode refinements."
  printf '%s\n' "3. [ ] Redacted multi-error startup reporter exiting with code `1` on failure."
  printf '%s\n' "4. [ ] Updated `.env.example` and `.gitignore`, plus unit tests for valid/invalid configs."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
