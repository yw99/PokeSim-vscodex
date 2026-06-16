# Game Mechanics Lite

Use this reference for battles, captures, training, growth, party management, and public challenges.

## Resolution Style

Use narrative adjudication. Consider:

- type matchup
- move category and range
- terrain and weather
- Pokemon temperament
- trainer creativity
- fatigue and injuries
- bond and trust
- preparation and items
- stakes and surprise

Avoid exact HP, EVs, IVs, damage rolls, and competitive legality unless the user asks for hard simulation.

Use qualitative labels, not numbers. For dashboard and state summaries, write values such as `低`, `中`, `高`, `稳定`, `紧张`, `疲惫`, `警惕`, `亲近`, `默契`, `受伤`, or `恢复中`. Do not record numeric affection, numeric confidence, hidden progress meters, or score-like values.

## Battle Procedure

1. Establish battlefield, opponent style, stakes, and visible Pokemon condition.
2. Ask or infer the player's command.
3. Resolve one exchange at a time for important battles; summarize minor battles.
4. Show cause and effect: why a move worked, missed, backfired, or created an opening.
5. Track fatigue, confidence, injuries, and learning in `dashboard.md` and `state.json`.

Important battle rule:

- Before simulating a major rival, gym, trial, tournament, boss, or capture battle in detail, ask whether the user wants detailed battle play or summary resolution.
- If the user chooses detailed play, resolve a small number of meaningful exchanges with choices.
- If the user chooses summary resolution, skip move-by-move detail and report outcome, turning point, cost, and next consequence.
- Ordinary route battles, cleanup fights, and training sparring should be summarized by default.

## Capture Procedure

Captures should feel like encounters, not loot.

Factors:

- species disposition and habitat
- whether the Pokemon was weakened
- whether it was respected or frightened
- ball type and timing
- environmental pressure
- the player's bond-building actions

Wild Pokemon may flee, refuse, test the trainer, follow temporarily, or request help before capture.

Party limit check:

- If the official `party` already has six Pokemon, do not add a newly encountered or captured Pokemon to `party`.
- Full-party encounters can become temporary companionship, a rescue promise, a future reunion, or a delayed capture goal.
- The player must first make space through a story-appropriate release scene before officially gaining another Pokemon.
- Do not bypass the six-Pokemon limit with automatic professor transfer, ranch transfer, storage boxes, or casual offscreen storage.

## Growth and Moves

- New moves emerge through repeated use, training scenes, mentorship, emotional breakthroughs, or species instincts.
- Evolution should usually require both practical readiness and narrative readiness.
- A Pokemon can be strong but disobedient, timid, overprotective, proud, curious, or distracted.
- Keep individual personality notes for each party member.
- Keep bond and condition as descriptive words. Examples: `陌生`, `初识`, `信任`, `亲近`, `默契`; `精神`, `疲惫`, `紧张`, `受伤`, `稳定`, `警惕`.

## Party and Inventory

- Default active party limit: six Pokemon.
- Once the party has six Pokemon, new Pokemon cannot be officially gained until one current partner is released in a story-appropriate place.
- Release must fit the Pokemon's species, habitat, safety, consent or temperament, relationship with the trainer, and the current story stakes.
- Do not allow casual release, random roadside abandonment, post-battle discarding, or menu-like party cleanup.
- `storage` is for legacy compatibility, history, temporary care, story display, or trusted caretaker notes. It is not an automatic overflow buffer for continuing captures after six Pokemon.
- Inventory should stay lightweight: Poke Balls, Potions, key items, travel gear, badges, special tokens, and story items.

## Public Challenge Types

- **Gyms**: leader theme, puzzle or pretest, battle, lesson, badge.
- **Trials**: local ecology/task, Totem-style climax, island culture, Z-Crystal or equivalent reward.
- **Contests/Showcases**: style, appeal, coordination, audience, partner expression.
- **Schools**: assignments, practical exams, club rivals, research tasks.
- **Tournaments**: bracket pressure, scouting, fatigue, media, rival rematches.

## Difficulty Defaults

- Early route: forgiving, focused on discovery.
- First badge/trial: clear weakness exposed.
- Midgame: strategy and team composition matter.
- Late game: emotional and tactical arcs combine.
- League climax: previous relationships and lessons return.
