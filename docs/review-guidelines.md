# Review Guidelines

> CodeRabbit loads this file (via `knowledge_base.code_guidelines` in
> `.coderabbit.yaml`) and reviews every PR against it. **This is prose, not
> code — anyone can propose edits here without touching YAML.** The team lead
> owns it; changes land through a normal (reviewed) PR.

These rules tell the AI reviewer what "good" looks like here. They exist so a
human reviewer never has to re-explain the same expectation twice.

## 1. Time-of-check to time-of-use (TOCTOU)

- Never check a resource in one step and use it in another. No
  `os.path.exists()` → `open()`, no "read balance, then write balance" without a
  lock or transaction.
- Prefer atomic operations: `open(path, "x")`, `tempfile.mkstemp` +
  `os.replace`, `SELECT ... FOR UPDATE`, or a DB unique constraint.
- File names and IDs from users must be resolved and bounds-checked **once**,
  then used — see `app/storage.py:resolve_within` for the pattern we want.

## 2. Third-party integrations need extra attention

Anything under `app/integrations/**` talks to a system we do not control. For
these changes the AI should be stricter, and a **senior human must sign off**:

- Every outbound call has an explicit timeout.
- Money movement (and anything non-idempotent) uses an idempotency key.
- No tokens, secrets, card data, or PII in logs or error messages.
- Callers receive typed, narrow results — never a raw response object.
- 4xx, 5xx, and network/timeout failures are handled distinctly.

## 3. Input validation at the edge

- Validate every request input with a Pydantic model or an explicit guard.
- Return correct status codes; never leak stack traces to clients.

## 4. Style / low-value nits

- Formatting and import order are handled by `ruff` in CI — the AI should not
  spend a comment on them. Focus human-relevant feedback on correctness,
  security, and clarity.

---

### How to change these rules

1. Open a PR editing this file (or `.coderabbit.yaml` for structural rules).
2. CodeRabbit and a human review it like any other change.
3. Once merged, the new policy applies to the next PR automatically.
