# Order Service — CodeRabbit showcase

A deliberately small FastAPI service that exists for one reason: to **show why an
AI reviewer like [CodeRabbit](https://coderabbit.ai) makes human PR review
better** — faster, more consistent, and focused — **without replacing the human**.

The interesting files here are not the app. They're the **review policy**:

| File | What it is | Who edits it |
| --- | --- | --- |
| [`.coderabbit.yaml`](.coderabbit.yaml) | The review rules: per-path instructions, auto-labels, enabled tools | Team lead |
| [`docs/review-guidelines.md`](docs/review-guidelines.md) | Plain-English standards CodeRabbit reviews against | Anyone (via PR) |
| [`custom_rules/python/*.yml`](custom_rules/python) | Deterministic ast-grep rules (guaranteed catches) | Team lead |

## The philosophy: augment, don't replace

CodeRabbit runs on every PR **before** a human opens it and does the tedious,
repeatable part of review:

- catches a whole class of bugs the team keeps agreeing to prevent (here: TOCTOU
  races) — every time, without anyone remembering to look;
- flags the changes that deserve a **slower human read** (third-party
  integrations, money, auth) and auto-labels them `needs-careful-review`;
- posts deterministic linter/security results inline so they're not a separate
  tab to check.

The human reviewer still approves. They just arrive to a PR that's already been
triaged, so their attention goes to design, trade-offs, and intent — the things
only a person should decide.

```
 PR opened ──► CodeRabbit review (rules below) ──► labels + inline comments
                                                       │
                                                       ▼
                                         Human reviewer approves / discusses
```

## The two levers your team lead controls

### 1. Natural-language rules — `path_instructions` (edit in plain English)

In `.coderabbit.yaml`, rules are attached to file globs. Example, verbatim from
this repo — the TOCTOU rule applied to all Python:

```yaml
- path: "**/*.py"
  instructions: >
    TOCTOU / race conditions (CWE-367): FLAG any place that checks a resource and
    then uses it in a separate step ... Prefer atomic operations: open() with
    mode "x"/"r" inside try/except, tempfile + os.replace(), SELECT ... FOR
    UPDATE, or a database unique constraint.
```

…and the "review this harder" rule for third-party code:

```yaml
- path: "app/integrations/**"
  instructions: >
    HIGH-ATTENTION third-party integration code. Review harder and slower.
    Require an explicit timeout ... idempotency keys for anything that moves
    money ... no tokens/PII in logs ... recommend a human sign-off before merge.
```

To add a policy ("always require an audit log on deletes", "flag new env vars"),
the lead just adds another `path` + `instructions` block. No code.

### 2. Deterministic rules — `custom_rules/` (guaranteed catches)

When "the AI should probably notice" isn't good enough, back it with a structural
[ast-grep](https://ast-grep.github.io) rule. This repo ships three for TOCTOU
(`os.access`, `exists()`-then-`open()`, insecure `mktemp`). These fire the same
way every time and are wired in via:

```yaml
tools:
  ast-grep:
    essential_rules: true
    rule_dirs: ["custom_rules"]
```

### 3. Auto-labels — make "needs a careful human" visible

`labeling_instructions` in the config tag PRs that touch integrations, auth, or
money with `needs-careful-review` / `security` so a senior human is pulled in.

## Run the app locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload   # http://127.0.0.1:8000/docs
pytest
ruff check .
```

## Setting up CodeRabbit on this repo

1. Push this repo to GitHub (or GitLab).
2. Go to <https://app.coderabbit.ai>, sign in with GitHub, and authorize the org.
3. Enable CodeRabbit on the repository. That's it — it reads `.coderabbit.yaml`
   from the default branch automatically; no CI secret or workflow is required
   for reviews.
4. Open the demo PR (next section) and watch it review.

> Keep `.coderabbit.yaml` on your default branch. CodeRabbit reads the config
> from `main`, so policy changes take effect once merged — which means every
> policy change is itself peer-reviewed.

## See it work

This whole project lands via a pull request from the `test` branch into `main`,
so the very first thing CodeRabbit reviews is the service itself.

> **Config lives on the default branch.** CodeRabbit reads `.coderabbit.yaml`
> from the PR's *base* branch. So the custom `path_instructions` and ast-grep
> rules become active for every PR *after* this one merges into `main`. To see
> them applied on this first PR too, merge `.coderabbit.yaml` (and
> `custom_rules/`, `docs/review-guidelines.md`) to `main` first, then open the
> `test → main` PR.

To demo the TOCTOU catch on a later PR, add code that checks a file and then
opens it in a separate step (e.g. `os.access(path, ...)` followed by
`open(path)`), push it to a branch, and open a PR — CodeRabbit will flag it
against both the natural-language rule and the ast-grep rule.
