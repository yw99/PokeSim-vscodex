# Anime Story Patterns

Use this reference when planning or revising the campaign journey.

## Season Spine

Default season shape:

1. **Departure**: the trainer receives or meets a first partner, learns a personal goal, and leaves home.
2. **Early road**: small towns, first captures, first rival friction, basic battle lessons, local Pokemon problems.
3. **First milestone**: first gym/trial/contest or public challenge; the trainer learns that enthusiasm is not enough.
4. **Traveling rhythm**: episodic local stories alternate with training, captures, companion arcs, and faction clues.
5. **Midseason pressure**: rival advances, villain team becomes visible, partner conflict or team weakness appears.
6. **Regional mystery**: legendary/ecological/cultural issue ties local episodes together.
7. **Late badges/trials**: stronger opponents force strategy, teamwork, and identity choices.
8. **Crisis arc**: faction or environmental event intersects with the player's route.
9. **League/festival climax**: tournament, Grand Festival, school exam, island challenge finale, or equivalent.
10. **Afterglow**: consequences, goodbyes, next-region hooks, team reflection.

## Episode Rhythm

For normal turns, use a compact episode loop:

- Open with sensory location detail or an immediate character beat.
- Show a local problem, mystery, rival action, or Pokemon behavior.
- Let the player choose an approach.
- Resolve with a consequence, new clue, bond shift, training progress, or world update.
- Update the dashboard and log.

## Fast-Paced Play

Default to longer story responses with faster campaign progress. Treat each reply like a meaningful scene or scene cluster, not a single small action.

- Skip routine walking, shopping, waiting, sleeping, and repetitive training unless the user asks to play them.
- Compress uneventful travel into a few vivid lines and arrive at the next meaningful choice.
- Use broad summary for minor battles, minor errands, and low-stakes captures.
- Keep the dashboard terse even when the story prose is longer.
- Do not put future arcs, planned twists, or unrevealed foreshadowing into dashboard-visible state.
- Let `story-bible.md` and `world-clock.md` hold hidden plans and offscreen motion.

## 人物传记 / 里程碑传记

Use this section when `state.json.narrative.mode` is `milestone_biography`.

Write like a character biography rather than an episode transcript. Each turn should cover a milestone stage: several days of road life, a city-to-city transition, a public challenge setup, a relationship turn, a training philosophy shift, or arrival at the next major crisis.

- Target about `1200-1800` Chinese characters for each story response.
- Write in broad narrative paragraphs, not command-by-command narration.
- Include phase, turning point, cost, relationship change, party growth, world consequence, and the next strategic crossroads.
- Skip routine walking, shopping, rest, ordinary training, ordinary wild battles, and low-risk captures unless they change the milestone outcome.
- Resolve important battles as biography-like summaries by default; enter detailed round-by-round battle only when the user explicitly asks.
- Keep dashboard-visible state terse and factual; the biography prose belongs in chat, `session-log.md`, and concise summaries.

### 路线级选项

In `milestone_biography`, choices must be mutually exclusive and major. Offer 2-4 options only when the next stage genuinely branches; do not force four options. Format formal route choices with ABCD labels only:

```md
**路线选择**
A. ...
B. ...
C. ...
D. ...
```

Use only the labels needed, with a minimum of `A.` and `B.` and a maximum of `D.`. Do not use numbered choices, bullet lists, unlabeled prompts, or minor action prompts as formal route choices.

Good route-level choices change:

- route priority, such as rushing badges versus detouring into a mystery
- training philosophy, such as speed, bond recovery, type coverage, or risk tolerance
- relationship direction, such as confronting a rival, traveling with an NPC, or keeping distance
- world involvement, such as reporting a faction clue, investigating quietly, or ignoring it for League progress
- next-stage objective, such as entering a city, staying in the wild, challenging a public event, or protecting a local community

Avoid small action choices like "walk forward", "ask one question", or "train a little" unless that choice represents a major direction for the next milestone.

## 低等待回合流程 / story_first

Use this section when `state.json.narrative.response_pipeline` is `story_first`.

The purpose of `story_first` is to improve perceived waiting time without shortening the story. Keep the `milestone_biography` target of `1200-1800` Chinese characters, but show the story before persistence and dashboard work. When `state.json.narrative.final_response_policy` is `repeat_story_after_sync`, the final response must 重新输出故事 and choices after persistence completes so the user can still see the full turn when Codex collapses or emphasizes the final message.

Turn order:

1. Read minimal active context: `state.json`, `story-bible.md`, `world-clock.md`, and recent `session-log.md`.
2. Load region, battle, capture, or faction references only when this turn needs them.
3. Send the full biography-style story and 2-4 mutually exclusive route-level choices as a user-visible working message, formatted with `A.`, `B.`, `C.`, and optionally `D.`.
4. After the choices, write exactly: `正在同步存档与面板，请等我确认后再继续。`
5. Then update state, logs, world clock, and dashboard files.
6. If `final_response_policy` is `repeat_story_after_sync`, finish with:
   - `**同步完成**`
   - `存档和 dashboard 已同步。`
   - `**本回合故事**` followed by the same story text.
   - `**路线选择**` followed by the same choices.
7. If no repeat policy is configured, finish with a short sync confirmation.

Do not expose long internal state updates in the story-first response. The story is for the user; persistence is for files. If persistence fails after the story is shown, start the final response with `**同步失败**`, report the failed file or command, repeat the story and choices, and repair persistence before advancing again.

## Common Arc Types

- **Partner trust**: a Pokemon resists, fears, protects, competes, or evolves emotionally before mechanically.
- **Rival mirror**: the rival embodies an alternate answer to the player's goal.
- **Local ecology**: habitat disruption, migration, weather, food chain, abandoned Pokemon, or human-Pokemon conflict.
- **Gym/trial prep**: scout the leader's style, train a counterplan, learn from failure.
- **Companion dream**: a traveling friend pursues contests, research, breeding, performance, cooking, archaeology, school, or ranger work.
- **Faction clue**: a theft, strange device, poacher, corporate project, cult rumor, or energy anomaly.
- **Festival episode**: contests, showcases, school events, markets, races, cooking, fishing, or local ceremonies.

## Choice Design

Offer 2-4 ABCD-formatted choices when the scene naturally branches. Good choices differ by method, not just destination:

- empathize with a Pokemon
- investigate a clue
- train or battle
- ask an NPC
- protect civilians
- set a trap
- travel onward

Always accept freeform user actions.

## Pacing Guardrails

- Do not rush badges or evolutions.
- Do not make every episode about villains.
- Let quiet travel, training, and Pokemon care matter.
- Let failure teach; avoid hard failure that ends the adventure unless the user requests high stakes.
- Keep recurring NPCs moving even offscreen.
- Skip low-value time when it does not change relationships, information, location, or stakes.
- Prefer "arrive at the interesting situation" over step-by-step travel.
