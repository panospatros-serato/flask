---
name: flaskr-gated-change
description: >-
  Implements incremental Flaskr tutorial UI/behavior changes with TDD, one
  commit per step, user verification before each push, and a PR only after the
  final approved push. Use when changing examples/tutorial (Flaskr), pairing
  template/CSS/docs updates, or when the user asks for gated commits, verify
  before push, test-driven tutorial edits, or a stepwise PR for Flaskr.
---

# Flaskr gated change

Workflow for small, reviewable changes to the Flaskr tutorial app
(`examples/tutorial/`) and its mirrored docs (`docs/tutorial/`).

## Defaults

- New feature branch from `main` before any edits (e.g. `flaskr-<short-topic>`).
- **TDD**: write failing tests first; confirm red before implementation.
- **One commit per step** (tests, then each template/CSS/docs slice).
- After every commit: **stop**. Do not push until the user verifies and says so.
- First push: `git push -u origin HEAD`; later pushes: `git push`.
- **Open a PR only after** the user confirms the final push looks good.
- Keep `docs/tutorial/` snippets/prose in sync with `examples/tutorial/` (docs last).
- Do not invent credentials; for visual checks use the [demo-flaskr](../demo-flaskr/SKILL.md) skill.

## Execution order

1. **Branch** from up-to-date `main`.
2. **Failing tests** in `examples/tutorial/tests/` — commit → pause → push when approved.
3. **App change(s)** — one commit each (e.g. list template, then edit template, then CSS). After UI commits that need eyeballing, spin up the demo (see below) and pause for visual verify before push.
4. **Verify green** — re-run the relevant pytest targets; fixup commit only if needed (same pause/push gate).
5. **Docs** — update matching `docs/tutorial/*.rst` snippets and explanations — commit → pause → push when approved.
6. **PR** — only after the user OKs the remote branch.

## UI / template notes

- Prefer patterns already taught in the tutorial (e.g. `confirm('Are you sure?')` for destructive actions, POST forms to existing views).
- Prefer `<button>` over `<input type="submit">` when the control needs an icon plus label; use inline SVG (no icon CDN/emoji). Decorative SVG: `aria-hidden="true"`; keep visible text as the name.
- List/header actions: override `.content form` flex and submit `min-width` so controls stay compact beside Edit; set `cursor: pointer` on clickable buttons.
- Author-only controls stay behind the same `g.user['id'] == post['author_id']` gate as Edit.

## Visual check

When the user needs to confirm look-and-feel, follow [demo-flaskr](../demo-flaskr/SKILL.md): init-db, seed, run `--debug`, verify `/` and `/static/style.css` return 200. Tell them **http://127.0.0.1:5000** and **demo** / **demo123**. Apply CSS/template tweaks, then ask them to hard-refresh before the next push gate.

## Do not

- Push or open a PR without an explicit go-ahead at that gate.
- Bundle unrelated steps into one commit.
- Change `blog.py` auth/delete semantics unless the request requires it.
- Commit `.cursor/` noise or secrets; only commit a skill when the user asked to add it to the repo.
