---
name: flaskr-ui-elements
description: >-
  Rules for Flaskr tutorial UI controls: icon-and-label buttons, inline header
  actions, danger styling, and hover cursors. Use when adding or changing
  buttons, icons, delete/edit actions, or other interactive elements in
  examples/tutorial templates or style.css.
---

# Flaskr UI elements

Conventions for interactive controls in the Flaskr tutorial app
(`examples/tutorial/`). Keep controls tutorial-simple: no icon libraries,
no emoji icons, no JS UI frameworks.

## Icon + label

- **The delete icon must be inline with the delete text.**
- Same rule for any icon+label control: icon and text share one horizontal line, vertically centered, with a small gap — never stacked, and never icon-only when a text label was requested.
- Use a `<button>` (not `<input type="submit">`) so the control can contain both an SVG and text.
- Inline SVG only; `class="icon"`, `aria-hidden="true"`, `focusable="false"`. Visible text is the accessible name.
- CSS pattern:

```css
button.danger {
  display: inline-flex;
  align-items: center;
  gap: 0.35em;
  cursor: pointer;
  font: inherit;
  background: none;
  border: none;
  padding: 0.5rem;
}

button.danger .icon {
  width: 1em;
  height: 1em;
  flex-shrink: 0;
}
```

## Placement in post headers

- Author actions (Edit link, Delete form) sit in the post `<header>` beside the title block, gated by `g.user['id'] == post['author_id']`.
- Wrap destructive POST actions in `<form class="inline" …>` so they do not pick up `.content form`’s vertical flex layout.
- Override submit `min-width` inside `.post > header form.inline` so the control stays compact next to Edit.

```css
.post > header form.inline {
  display: inline;
  margin: 0;
}

.post > header form.inline button[type=submit] {
  min-width: 0;
}
```

## Interaction affordances

- Clickable buttons use `cursor: pointer`.
- Destructive actions use `class="danger"` (color `#cc2f2e`) and keep the existing `onclick="return confirm('Are you sure?');"` pattern unless the user asks otherwise.
- Match Edit/Delete visual weight: padding similar to `header .action`, no oversized default submit width.

## Checklist before done

- [ ] Icon and label are inline (same row), not stacked
- [ ] Control is compact in the header next to sibling actions
- [ ] Hover shows pointer cursor
- [ ] No external icon font/CDN; SVG is inline
- [ ] Hard-refresh demo and confirm visually when the user is reviewing look-and-feel
