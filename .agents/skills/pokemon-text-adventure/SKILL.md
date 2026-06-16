---
name: pokemon-text-adventure
description: Run and maintain a Chinese Pokemon interactive text adventure in Codex with persistent campaign state, configurable narrative granularity, and a VS Code Markdown/SVG dashboard. Use when the user wants to start or continue a Pokemon adventure, update or inspect a trainer panel, render a side-by-side visual dashboard, manage party/badges/quests/event chains/news, play battles or captures, use biography-like milestone pacing, or simulate anime-style Pokemon journeys with game-faithful lore.
---

# Pokemon Text Adventure

Use this skill to run a long-form bilingual Pokemon text adventure in the Codex chat while keeping a visual campaign dashboard open in VS Code. The dashboard uses ordinary Markdown plus generated SVG, so v1 requires no VS Code extension and no localhost server.

## Operating Model

Maintain two parallel surfaces:

- **Codex chat**: immersive story narration, choices, questions, scene resolution, and user interaction.
- **VS Code side panel**: open `pokemon-campaigns/<campaign>/visual/dashboard.md` with `Markdown: Open Preview to the Side`.

Treat `state.json` as the single machine-readable source of truth. Regenerate all visual files from it after each state-changing turn.

When `state.json.narrative.response_pipeline` is `story_first`, the user should see the story before file persistence finishes: send the long story and choices as a user-visible working message, then update files. If `state.json.narrative.final_response_policy` is `repeat_story_after_sync`, the final response must repeat the same story and choices after the sync result so the story remains visible after the turn completes.

## Starting a Campaign

When the user starts a new campaign:

1. Ask the opening questions from `assets/templates/opening-questionnaire.md`.
2. Read `references/canon-overview.md`, `references/anime-story-patterns.md`, and the selected `references/regions/*.md`.
3. If internet access is available and the user wants canon verification, search reliable sources for the selected region, starters, major locations, League structure, and requested canon elements. Record short citations in `sources.md`. If internet access is unavailable, continue from bundled references and note that in `sources.md`.
4. Create `pokemon-campaigns/<campaign-name>/` with:
   - `state.json`
   - `dashboard.md`
   - `story-bible.md`
   - `world-clock.md`
   - `session-log.md`
   - `sources.md`
   - `visual/dashboard.md`
   - `visual/dashboard.svg`
5. Fill `state.json` first, then run:

```bash
python3 .agents/skills/pokemon-text-adventure/scripts/render_dashboard.py pokemon-campaigns/<campaign-name>/state.json
```

6. Tell the user to open `pokemon-campaigns/<campaign-name>/visual/dashboard.md` in VS Code Markdown Preview.
7. Begin with an opening scene and 2-4 meaningful route choices formatted as `A.`, `B.`, `C.`, and optionally `D.`.

If the user leaves setup details blank, choose anime-appropriate defaults, record them in `story-bible.md`, and allow later revision.

## Bilingual Support

Use `state.json.language` as the campaign language. Supported values are `zh-CN` and `en-US`; if missing, default to `zh-CN`.

- New campaigns default to `zh-CN` unless the user asks for English with wording such as `Start a new English adventure`, `English text adventure`, or `切换到英文`.
- If the user asks `切换到英文`, `Switch to English`, `切换到中文`, or `Switch to Chinese`, update `state.json.language`, rerender the dashboard, and use that language for future story and management responses.
- For `zh-CN`, story prose, sync messages, final replay, and formal route heading use Chinese, including `**路线选择**` and `正在同步存档与面板，请等我确认后再继续。`
- For `en-US`, story prose, sync messages, final replay, and formal route heading use English. Use `**Route Choices**` and `Syncing the save and dashboard. Please wait for my confirmation before continuing.`
- Choices always use `A.`, `B.`, `C.`, and optionally `D.` in both languages.
- Dashboard rendering follows `state.json.language` for fixed UI labels only. Do not automatically translate existing campaign state content; new English campaigns should write state titles, summaries, and logs in English from the start.
- Save management commands should support both Chinese and English wording, for example `列出存档` / `List saves`, `查看存档` / `Show save`, `读取存档` / `Load save`, `保存当前存档` / `Save current campaign`, and `删除存档` / `Delete save`.

## Continuing a Campaign

Before each turn:

1. Read `state.json`, `story-bible.md`, `world-clock.md`, and the latest `session-log.md` entries. Read `dashboard.md` only when the user asks to inspect the panel or when state reconciliation requires it.
2. Read `state.json.narrative.mode` before deciding story granularity. If absent, use the regular anime scene-cluster pacing.
3. Read `state.json.narrative.response_pipeline`, `update_timing`, `context_strategy`, and `final_response_policy`. If absent, use strict synchronous behavior.
4. Load only relevant references:
   - `references/game-mechanics-lite.md` for battle, capture, party, moves, growth, contests, trials, or training.
   - `references/factions-and-world-events.md` for news, offscreen faction motion, rumors, ecology, rival progress, or regional consequences.
   - The current region file for local routes, culture, institutions, and story anchors.
5. Resolve the player's action in the campaign language from `state.json.language`.
6. If `response_pipeline` is `story_first`, send the full story and 2-4 major ABCD-formatted route choices before file edits. This story must be a normal user-visible working message, not only the final response.
7. After the choices, write the fixed sync prompt in the campaign language.
8. Update `state.json`, `session-log.md`, `world-clock.md`, and any other narrative files.
9. Run `scripts/render_dashboard.py` to refresh `visual/dashboard.md`, `visual/dashboard.svg`, and the root `dashboard.md`.
10. If `final_response_policy` is `repeat_story_after_sync`, end with the sync result, then repeat the same story and route choices in the final response. Otherwise, end with a short final confirmation, for example `存档和 dashboard 已同步。`

Final response format for `repeat_story_after_sync`:

```md
**同步完成**
存档和 dashboard 已同步。

**本回合故事**
...完整故事...

**路线选择**
A. ...
B. ...
C. ...
D. ...
```

Only include the labels actually used: at least `A.` and `B.`, at most `D.`.

For `en-US`, use:

```md
**Sync Complete**
Save files and dashboard are synchronized.

**This Turn**
...complete story...

**Route Choices**
A. ...
B. ...
C. ...
D. ...
```

If file updates or dashboard rendering fail after a story-first response, use the same final format but start with `**同步失败**`, include the failing file or command, repeat the story and choices, and state that the story is this turn's narrative truth and the next turn should repair persistence before advancing. If the user explicitly asks to update the dashboard before story output, use strict synchronous behavior for that turn without changing the saved default.

Never invent persistent state from memory when the files exist. If there is a conflict, trust `state.json`, then reconcile prose files.

## Save Management

Use these simple Chinese or English save commands when the user asks to manage campaign saves:

- `列出存档`: run `python3 .agents/skills/pokemon-text-adventure/scripts/manage_campaigns.py list` and show each save's campaign name, directory, region, trainer, location, badge progress, last update, and dashboard path.
- `查看存档 <名称或目录名>`: run `manage_campaigns.py summary <query>`, show the matching save summary, and do not switch the active adventure context.
- `读取存档 <名称或目录名>`: run `manage_campaigns.py resolve <query>`. If exactly one save matches, read that campaign's `state.json`, `story-bible.md`, `world-clock.md`, and recent `session-log.md`, then state that subsequent adventure turns should use that campaign. Also tell the user the matching `visual/dashboard.md` path. Do not advance the story unless the user also asks to continue.
- `保存当前存档`: do not advance the story. If pending narrative changes or cache files exist, synchronize them into the campaign files first; otherwise rerun `render_dashboard.py` for the active campaign and confirm the dashboard is current.
- `删除存档 <名称或目录名>`: first resolve and summarize the target save, then ask for exact confirmation in the form `确认删除 <目录名>`. Do not delete on the first request.
- English equivalents are `List saves`, `Show save <name>`, `Load save <name>`, `Save current campaign`, and `Delete save <name>`. Use the user's request language for the response, while keeping helper script JSON keys in English.

Save lookup rules:

- Match campaign directory names first, then `state.json.campaign_name`; partial matches are allowed only when they produce exactly one result.
- If multiple saves match, list candidates and ask the user to specify one. Never guess.
- If no save matches, list available saves and ask for a valid directory or campaign name.

Deletion safety rules:

- Delete only one direct child directory under `pokemon-campaigns/`, and only after exact confirmation.
- Reject empty names, `.`, `..`, wildcard patterns, absolute paths outside `pokemon-campaigns/`, and any target that is not a campaign directory with `state.json`.
- Never delete `.agents/skills`, `assets`, `references`, `.claude`, the project root, or multiple campaign directories from one command.

## Dashboard Rules

The side-panel dashboard should feel like a compact RPG/MMO status panel, not a prose document. It must show:

- Trainer name, pronouns, hometown/origin, goal, region, and current location.
- Party of up to six Pokemon with bond, condition, known moves, and personality notes.
- Badge/trial/contest progress.
- Main quest, side quests, commissions, mysteries, and next hooks.
- Event chain: major story events only, not turn-by-turn tactics.
- News/rumors and offscreen rival or faction motion only when the player has learned them and they matter now.

Use `visual/dashboard.svg` for the polished layout and `visual/dashboard.md` for Markdown fallback. Keep all text derived from `state.json`.

Hard display rules:

- Write dashboard fields as keywords, short phrases, or tags. Do not put full sentences in dashboard-visible fields.
- Use generated dashboard panel titles in the campaign language. Chinese examples: `训练家`, `进度`, `队伍`, `任务`, `重大事件`, `委托 / 谜团`, and `世界动态`. English examples: `Trainer`, `Progress`, `Party`, `Quests`, `Milestones`, `Requests / Mysteries`, and `World`.
- Use the fixed SVG layout: `队伍` belongs in the expanded middle-left large panel, `任务` in the expanded middle-right panel, and `重大事件` in the compact top-right panel.
- Keep party tiles spacious enough for six slots. Use multi-column compact lists for `重大事件` and `世界动态` when needed.
- Bold field keywords in both Markdown and SVG dashboard output, for example `性别`, `来自`, `目标`, `地点`, `劲敌`, then render the value in normal weight.
- In the trainer panel, place `来自` directly under `性别`; place changing location fields such as `地点` at the bottom of the trainer panel.
- Do not show standalone trainer travel status or campaign tone in the dashboard. Keep those in `state.json`, logs, or prose if needed.
- Do not show inventory or item fields on the dashboard. Record story-important Pokemon-related items in `state.json`, `session-log.md`, or prose, but keep the visible panel focused on character, party, progress, tasks, events, and world state.
- Do not render `tags` or `keywords` as dashboard hashtags. Treat them as internal categorization for filtering, search, and future state updates.
- Do not add freeform tag/note columns to dashboard fallback tables. Party notes, personalities, and hidden labels stay in `state.json` unless promoted into story text or an allowed visible status.
- In dashboard list labels, show status words only when they are exactly `当前` or `待发生`; hide other status terms in the panel while preserving them in state files and logs.
- Sort dashboard-visible lists so entries marked `当前` appear first.
- Render the visible status word `当前` in red in both SVG and Markdown fallback. Render `待发生` normally.
- Do not put universal trainer kit items in dashboard-visible item lists: trainer cards, Pokedexes, regional maps, standard Poke Balls, potions, phones, wallets, and similar items are assumed baseline.
- Store story-important Pokemon-related items in `inventory.special_items` or cleaned `inventory.key_items` even though the dashboard does not display an inventory panel. Keep ordinary supplies in count fields and keep non-Pokemon keepsakes in logs or `inventory.story_items`.
- Show only what has happened, what is currently visible, or what the player can act on now.
- Do not show completed tasks, completed commissions, closed side quests, or solved mysteries on the dashboard. Archive them in `session-log.md`, `event_chain`, or prose summaries instead.
- Do not show unrevealed information, future route plans, distant foreshadowing, hidden faction movement, or author-side plot notes on the dashboard. Put those in `story-bible.md` or `world-clock.md` instead.
- Render earned badges as local attribute badge icons, not official Pokemon badge artwork. Badge state may include `title`, `type`, `theme`, and `gym`; the renderer uses type/theme to choose the matching local icon in `assets/badges/`.
- When a local badge asset exists, display the downloaded/local badge image directly without wrapping it in a fixed badge frame, background shape, or colored plate. Preserve the asset's own silhouette; use the colored SVG text badge only as a missing-asset fallback.
- At campaign start, write the public gym challenge structure into `progress.badge_plan` so the progress panel can show planned gym attribute silhouettes before badges are earned. This public League challenge structure is not future plot leakage.
- Keep `progress.badges` for earned badges only; keep `progress.badge_plan` for planned slots such as `slot`, `title`, `type`, `gym`, and `city`. Unreached planned slots render as dark silhouettes of their attribute icons.
- Badge icon files should use the renderer's type slugs such as `fire`, `water`, `grass`, `electric`, `psychic`, `rock`, `ground`, `poison`, `normal`, `fighting`, `flying`, `bug`, `ghost`, `dragon`, `dark`, `steel`, `ice`, and `fairy`. If a local asset is missing, the renderer falls back to the original SVG text badge.
- If replacing placeholder badge icons with downloaded free assets, keep them local, prefer CC0/MIT/CC-BY assets that allow modification and redistribution, and record source URL, author, license, and attribution text in `assets/badges/LICENSES.md`.
- Use qualitative states instead of numbers: `低`, `中`, `高`, `稳定`, `紧张`, `疲惫`, `警惕`, `亲近`, `默契`, `受伤`, `恢复中`.
- Do not write numeric affection, hidden progress, score-like values, or slash values such as `初识 / 34`.
- Keep each visible item to one compact label, for example `镇口对战`, `节奏压制`, `火球鼠警惕`, `前往吉花市`.
- Keep `重大事件` and `世界动态` high-signal. Do not list every exchange, command, small tactical success, routine rumor, or distant hint.

## State Discipline

Use the schema from `assets/templates/state.json`.

- Keep JSON valid.
- Prefer short arrays for dashboard fields.
- Use `event_chain` for visible chronology.
- Use `quests.main`, `quests.side`, `quests.commissions`, and `quests.mysteries` for task panels.
- When a task, commission, or mystery is completed, mark its `status` with a clear completed value such as `已完成`, `已解决`, or `结案`; the renderer hides it from the active dashboard.
- Use `world.news`, `world.factions`, `world.pending_consequences`, and `rival.progress` for offscreen movement.
- Update `last_updated` after every state write.
- Prefer `title`, `status`, and `tags` for state objects, but dashboard labels should display only the title plus the allowed status words `当前` or `待发生`. Keep `detail` for logs and private notes; the renderer intentionally de-emphasizes it.
- Keep `inventory.key_items` and `inventory.special_items` restricted to important special Pokemon-related items gained through play. Do not add baseline trainer equipment such as trainer cards, Pokedexes, or maps.
- Keep `party` as the official active team and never write more than six Pokemon into it. Existing `storage` data is only for history, temporary care, story display, or compatibility; do not use it as an automatic overflow buffer for a seventh Pokemon.
- Move offscreen or unrevealed events to `world-clock.md`; copy them into `state.json` only when the player has learned or triggered them.

## Narrative and Mechanics

- Use anime pacing: travel, encounters, local problems, training setbacks, rivals, companions, emotional climaxes, and tournament arcs.
- If `state.json.narrative.mode` is `milestone_biography`, write in 人物传记 style: cover a milestone stage, several days of travel, one major relationship turn, or arrival at the next major situation in one response.
- For `milestone_biography`, target about `1200-1800` Chinese characters per story response. Emphasize phase, turning point, cost, relationship change, party growth, world consequence, and the next strategic crossroads.
- If `response_pipeline` is `story_first`, keep the `1200-1800` target and output the story before persistence work. Do not shorten the story merely to reduce waiting time.
- For `milestone_biography`, skip route walking, rest, shopping, ordinary training, ordinary wild battles, and low-risk captures unless they change the milestone outcome. Summarize their effects on people, Pokemon, tasks, location, and stakes.
- For `milestone_biography`, resolve important battles in biography-like summary by default. Switch to detailed round-by-round battle only when the user explicitly asks to enter detailed battle simulation.
- For `milestone_biography`, end with 2-4 ABCD-formatted 路线级选项. Use `A.`, `B.`, `C.`, and optionally `D.` in order; do not force a fourth option. Each option must be mutually exclusive and have 重大影响, changing route priority, training philosophy, relationship direction, risk tolerance, faction stance, or next-stage objective.
- Do not use numbered lists, bullet lists, unlabeled prose, or minor action prompts as the formal route choices.
- Accept freeform user actions in any mode. If the user gives a small action while in `milestone_biography`, absorb it into the next milestone-scale narration instead of reverting to step-by-step simulation.
- Use game canon for regions, habitats, type logic, gyms/trials, League systems, regional culture, and villain-team motives.
- The player is an original trainer. Canon characters may appear as mentors, guests, competitors, or news subjects, but do not replace the player's agency.
- Use lightweight mechanics: type matchup, terrain, move familiarity, partner bond, fatigue, morale, preparation, and stakes. Avoid HP formulas, EV/IV math, or competitive legality unless asked.
- The official party limit is six Pokemon. Once the party already has six, the player cannot officially gain another Pokemon through automatic transfer, professor storage, ranch storage, or casual menu-like release. A new Pokemon may temporarily follow, receive help, or promise to meet again, but it must not be added to `party` until space exists.
- To make space after the party is full, design a story-appropriate release scene first. The location, habitat, ecology, Pokemon's will, farewell reason, and possible future connection must fit the species and current story. Reject casual requests such as "release anyone here" or "drop one after battle" as too abrupt, and turn them into a meaningful route objective.
- When a turn changes the official party from five Pokemon to six Pokemon, append this fixed note after the story and route choices. For `zh-CN`: `提示：你的队伍已经达到 6 只。之后若想正式获得新的宝可梦，需要先在剧情合适的地点，将一位伙伴放生到适合它生活的环境中。` For `en-US`: `Note: your party has reached 6 Pokemon. To officially gain another Pokemon later, you will first need to release one partner in a story-appropriate place where it can live safely.`
- Do not reproduce long official guide text, episode scripts, lyrics, or Pokedex passages. Use concise transformed summaries.
- Make each story response longer and more substantial than the dashboard text. Advance the plot in broad strokes instead of narrating every small beat.
- Skip unimportant travel, waiting, routine training, shopping, and rest time unless the user asks to play it.
- For important battles, ask whether the user wants detailed battle simulation or summary resolution. If they choose summary or do not opt in, resolve with outcome, key cost, and next consequence rather than turn-by-turn detail.
- Summarize ordinary battles, minor captures, and routine training quickly.

## Resource Map

- `references/canon-overview.md`: canon policy and continuity handling.
- `references/anime-story-patterns.md`: anime-style journey structure.
- `references/game-mechanics-lite.md`: battle, capture, growth, party, and public challenges.
- `references/factions-and-world-events.md`: background simulation, factions, news, and consequences.
- `references/vscode-dashboard.md`: how to use Markdown Preview and dashboard files.
- `references/regions/*.md`: condensed region notes.
- `assets/templates/*.md` and `assets/templates/state.json`: campaign file templates.
- `scripts/render_dashboard.py`: deterministic Markdown/SVG renderer.
- `scripts/manage_campaigns.py`: read-only save listing, summary, and resolution helper.
