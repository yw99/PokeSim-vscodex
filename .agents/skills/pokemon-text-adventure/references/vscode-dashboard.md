# VS Code Dashboard

Use this reference when explaining or refreshing the visual side panel.

## Recommended v1 Setup

No plugin and no localhost are required.

1. Open `pokemon-campaigns/<campaign>/visual/dashboard.md`.
2. Run `Markdown: Open Preview to the Side` from the VS Code Command Palette.
3. Optional: run `Markdown: Toggle Preview Locking` so the preview stays on the dashboard.
4. Keep Codex chat in the other editor group or side panel.

The Markdown file embeds `dashboard.svg` and includes a text fallback. When Codex updates and saves the files, VS Code Markdown Preview reflects the updated content.

## File Roles

- `state.json`: source of truth.
- `dashboard.md`: human-readable campaign panel in the campaign root.
- `visual/dashboard.svg`: polished game-like panel.
- `visual/dashboard.md`: preview wrapper that embeds the SVG and includes fallback status sections.

## When localhost is needed

Do not use localhost for v1. Consider it only if the user later asks for:

- clickable controls in the dashboard
- animated UI
- filters/search/sorting
- React/Vite components
- hot module reload

For static HTML, Microsoft Live Preview is the lightweight upgrade path. For React, use a normal dev server such as Vite.

## Visual Style

Use an original UI style: crisp panels, badge slots, party tiles, quest board, event chain, and news ticker. Do not depend on official Pokemon images or sprites.
