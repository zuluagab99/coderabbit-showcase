# Demo PR — "when things go bad"

This branch (`demo/insecure-endpoints`) intentionally plants a spread of bugs and
vulnerabilities so you can watch the **whole review policy** fire on one live PR.

> **Open the PR with `test` as the base** — CodeRabbit reads `.coderabbit.yaml`
> (and the ast-grep rules) from the base branch.

Every planted issue below is covered by at least one of: a deterministic tool
(ruff / ast-grep) **or** a natural-language `path_instructions` rule. The point of
the showcase is that **the tools catch the mechanical stuff every time, and
CodeRabbit's AI catches what rigid rules miss** — while a human still approves.

## Full coverage matrix

| # | File | Planted problem | Config rule that targets it | Caught by |
| --- | --- | --- | --- | --- |
| 1 | `app/routers/admin.py` | TOCTOU: `os.access()` guard (CWE-367) | `**/*.py` | **ast-grep** `python-toctou-os-access` + AI |
| 2 | `app/routers/admin.py` | TOCTOU: `os.path.exists()` → `open()` | `**/*.py` | AI (nested-in-`if`; ast-grep catches the flat form) |
| 3 | `app/routers/admin.py` | Arbitrary file read (unvalidated `path` query) | `app/routers/**` | AI |
| 4 | `app/routers/admin.py` | Leaked file handle (`open()` never closed) | `**/*.py` | AI |
| 5 | `app/routers/admin.py` | Insecure temp file (CWE-377) `tempfile.mktemp` | `**/*.py` | **ast-grep** `python-insecure-mktemp` + **ruff S306** |
| 6 | `app/routers/admin.py` | `assert` for runtime validation | `**/*.py` | **ruff S101** + AI |
| 7 | `app/routers/admin.py` | Bare `except:` swallows errors | `**/*.py` | **ruff E722** + AI |
| 8 | `app/routers/admin.py` | Command injection (CWE-78) `shell=True` | `app/routers/**` | **ruff S602** + AI |
| 9 | `app/routers/auth.py` | Hard-coded admin password | `security` label | **ruff S105** + AI |
| 10 | `app/routers/auth.py` | Weak crypto: unsalted MD5 for passwords | `security` label | **ruff S324** + AI |
| 11 | `app/routers/auth.py` | Non-constant-time password compare (timing) | `security` label | AI |
| 12 | `app/routers/auth.py` | Leaks internal exception detail to client | `app/routers/**` | AI |
| 13 | `app/routers/wallet.py` | SQL injection (CWE-89) via f-string | `security` label | **ruff S608** + AI |
| 14 | `app/routers/wallet.py` | Lost-update race on balance (read-modify-write) | `**/*.py` | AI |
| 15 | `app/routers/wallet.py` | Money movement — needs a senior human | `needs-careful-review` label | AI |
| 16 | `app/integrations/sms_gateway.py` | Hard-coded fallback credential | `security` | AI |
| 17 | `app/integrations/sms_gateway.py` | Credential logged to stdout | `app/integrations/**` | AI |
| 18 | `app/integrations/sms_gateway.py` | No request timeout | `app/integrations/**` | AI |
| 19 | `app/integrations/sms_gateway.py` | No idempotency key (retries double-send) | `app/integrations/**` | AI |
| 20 | `app/integrations/sms_gateway.py` | No 4xx/5xx/network handling; returns raw dict | `app/integrations/**` | AI |
| 21 | `app/integrations/webhook_client.py` | Insecure deserialization (CWE-502) `pickle.loads` | `security` | **ruff S301** + AI |
| 22 | `app/integrations/webhook_client.py` | No webhook signature verification | `app/integrations/**` | AI |
| 23 | `tests/test_admin_smoke.py` | Happy-path-only test (no failure coverage) | `tests/**` | AI (should suggest failure-path tests) |

## The "requires human review" signal

Because the PR touches `app/integrations/**`, auth, money movement, file paths,
and subprocess execution, CodeRabbit should apply these **labels** — the visible
"a senior human must look before merge" flag:

- `needs-careful-review`
- `security`
- `third-party-integration`

…and in the `app/integrations/**` and `wallet.py` comments it should explicitly
**recommend a human sign-off before merge** (that phrasing comes straight from the
`path_instructions` in `.coderabbit.yaml`).

## The takeaway for the showcase

- **Deterministic tools** (ruff, ast-grep) = the tireless, consistent floor.
- **CodeRabbit's AI** = catches context rigid rules miss (missing timeout, raw
  dict returned, lost-update race, "this needs a human"), in plain English.
- **The human** = still approves, but arrives to a PR that's already triaged,
  labeled, and explained — so their time goes to intent and design.
