# Demo PR — "when things go bad"

This branch (`demo/insecure-endpoints`) intentionally adds broken code so you can
watch the review policy work on a live PR. **Open the PR with `test` as the base**
so CodeRabbit reads the rules from `.coderabbit.yaml`.

## What's planted, and what should catch it

| # | File | Problem | Caught by |
| --- | --- | --- | --- |
| 1 | `app/routers/admin.py` | `os.access()` then `open()` — **TOCTOU (CWE-367)** | ast-grep rule `python-toctou-os-access` **+** `**/*.py` path rule |
| 2 | `app/routers/admin.py` | `path` from query string → **arbitrary file read / traversal** | `app/routers/**` path rule (AI) |
| 3 | `app/routers/admin.py` | `open()` never closed — **resource leak** | AI review |
| 4 | `app/routers/admin.py` | `tempfile.mktemp()` — **insecure temp (CWE-377)** | ast-grep `python-insecure-mktemp` **+** ruff `S306` |
| 5 | `app/routers/admin.py` | `assert` for runtime validation (stripped under `-O`) | ruff `S101` + `**/*.py` path rule |
| 6 | `app/routers/admin.py` | bare `except:` swallows errors | ruff `E722` |
| 7 | `app/integrations/sms_gateway.py` | **hard-coded secret** in source | AI review (ruff misses it) |
| 8 | `app/integrations/sms_gateway.py` | **secret logged** to stdout | `app/integrations/**` path rule (AI) |
| 9 | `app/integrations/sms_gateway.py` | **no timeout** on outbound call | `app/integrations/**` path rule |
| 10 | `app/integrations/sms_gateway.py` | no idempotency key (retries double-send) | `app/integrations/**` path rule |
| 11 | `app/integrations/sms_gateway.py` | no 4xx/5xx/network handling; returns raw dict | `app/integrations/**` path rule |

Because the PR touches `app/integrations/**`, CodeRabbit should also apply the
`needs-careful-review`, `security`, and `third-party-integration` **labels** —
the signal that a senior human must look before merge.

## The point for the showcase

- **Deterministic tools** (ruff, ast-grep) catch the mechanical issues every time.
- **CodeRabbit's AI** catches what rigid rules miss — the hard-coded secret, the
  logged token, the missing timeout — and explains the risk in plain English.
- **The human** still approves. They arrive to a PR that's already triaged and
  labeled, so their time goes to intent and design, not bug-hunting.
