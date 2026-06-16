# pokemon-text-adventure

中文默认、支持 English 的 Codex 宝可梦文字冒险 skill。Codex 对话窗口负责叙事、选择、战斗和存档更新；VS Code Markdown Preview 负责显示游戏式状态面板。

A Codex Pokemon text-adventure skill with Chinese as the default language and English support. Codex handles story narration, choices, battles, and save updates; VS Code Markdown Preview displays the game-like status dashboard.

## 示例 / Examples

中文：

这是在 VS Code Markdown Preview 中显示的中文 dashboard 示例。

![中文 dashboard 示例](Example_dashboard.png)

English:

This is an English dashboard example displayed in VS Code Markdown Preview.

![English dashboard example](Example_dashboard-en.png)

## 功能 / Features

中文：

- 中文默认，可切换 English
- 客制化宝可梦世界观与故事线
- 可选战斗（基于剧情而非游戏风格）
- 六只队伍上限；满队后需要剧情合理的放生节点放生一只后才能正式获得新伙伴
- 本地持久化存档与记忆读取：`pokemon-campaigns/<campaign>/`
- VS Code 双窗口状态面板：训练家、队伍、徽章、任务、重大事件、世界动态
- 简单存档管理：列出、查看、读取、保存、删除
- to be continued...

English:

- Chinese by default, switchable to English
- Custom Pokemon-inspired worldbuilding and story arcs
- Optional battles, resolved through story-first narrative rather than strict game simulation
- Six-Pokemon party limit; once full, gaining a new partner requires a story-appropriate release scene first
- Local persistent saves and memory loading under `pokemon-campaigns/<campaign>/`
- VS Code side-panel dashboard for trainer, party, badges, quests, milestones, and world updates
- Simple save management: list, show, load, save, delete
- to be continued...

## 安装 / Installation

中文：

把 skill 目录放进项目的 Codex skills 路径，然后在 Codex 中使用 `$pokemon-text-adventure` 调用。

**建议：开局规划时使用 latest frontier model 和 highest effort，以获得更稳定的世界观、主线结构和长期剧情质量。后续日常故事生成可以切换到 lower effort、higher speed，甚至 smaller model，用更低等待时间换取更顺滑的交互体验。**

English:

Place the skill directory in the project-local Codex skills path, then invoke it in Codex with `$pokemon-text-adventure`.

**Recommendation: use the latest frontier model with highest effort during campaign setup, so the worldbuilding, main arc, and long-term story structure start from a stronger plan. For routine story turns afterward, you can switch to lower effort, higher speed, or even a smaller model to reduce waiting time and keep interaction smoother.**

```text
.agents/skills/pokemon-text-adventure/
```

```text
$pokemon-text-adventure
```

## 使用 / Usage

中文：

```text
开启一个新的宝可梦文字冒险
继续关都存档
列出存档
读取存档 kanto-linche-world-first
切换到英文
切换到中文
```

English:

```text
Start a new English Pokemon text adventure
Continue the Kanto save in English
List saves
Load save kanto-linche-world-first
Switch to English
Switch to Chinese
```

## 语言模式 / Language Mode

中文：

语言由每个存档的 `state.json.language` 决定。新存档默认 `zh-CN`，除非用户明确要求英文。切换语言只影响后续输出和 dashboard 固定 UI 文案，不会自动翻译已经写入存档的旧剧情文本。

- `zh-CN`: 中文故事、中文路线标题、中文 dashboard 固定标签
- `en-US`: 英文故事、英文路线标题、英文 dashboard 固定标签

English:

Language is controlled by `state.json.language` in each save. New saves default to `zh-CN` unless the user explicitly asks for English. Switching language only affects future output and fixed dashboard UI labels; it does not automatically translate existing story text already stored in the save.

- `zh-CN`: Chinese story text, Chinese route headings, Chinese fixed dashboard labels
- `en-US`: English story text, English route headings, English fixed dashboard labels

## 可视化面板 / Visual Dashboard

中文：

冒险存档会生成 `pokemon-campaigns/<campaign>/visual/dashboard.md`。在 VS Code 中打开该文件，然后执行 `Markdown: Open Preview to the Side`。面板不需要插件，也不需要 localhost。

English:

Each campaign generates `pokemon-campaigns/<campaign>/visual/dashboard.md`. Open that file in VS Code, then run `Markdown: Open Preview to the Side`. The dashboard needs no VS Code extension and no localhost server.

## 存档指令 / Save Commands

中文：

```text
列出存档
查看存档 <名称或目录名>
读取存档 <名称或目录名>
保存当前存档
删除存档 <名称或目录名>
确认删除 <目录名>
```

English:

```text
List saves
Show save <name>
Load save <name>
Save current campaign
Delete save <name>
Confirm delete <directory>
```

## 目录 / Structure

中文：

主要 skill 文件位于 `.agents/skills/pokemon-text-adventure/`，其中 `SKILL.md` 是入口，`assets/` 保存模板和素材，`references/` 保存世界观参考，`scripts/` 保存渲染与存档管理脚本。

English:

The main skill files live in `.agents/skills/pokemon-text-adventure/`. `SKILL.md` is the entry point, `assets/` stores templates and assets, `references/` stores lore references, and `scripts/` stores rendering and save-management helpers.

```text
.agents/skills/pokemon-text-adventure/
├── SKILL.md
├── agents/openai.yaml
├── assets/
├── references/
└── scripts/
```

## 素材说明 / Assets

中文：

`assets/badges/` 中的徽章图标是本项目原创像素风 SVG，占位用途为属性识别和进度展示。不要直接替换为官方宝可梦素材；如果使用第三方免费素材，请在 `assets/badges/LICENSES.md` 记录来源、作者和授权。

English:

Badge icons in `assets/badges/` are original pixel-style SVG assets for type recognition and progress display. Do not replace them with official Pokemon assets. If you use third-party free assets, record source URL, author, and license in `assets/badges/LICENSES.md`.

## 注意 / Notes

中文：

这是粉丝向本地工具，不包含官方素材、官方剧情文本、攻略长段落或图鉴原文。故事和世界观说明采用转述与压缩总结。

English:

This is a local fan-oriented tool. It does not include official assets, official story scripts, long guide excerpts, or Pokedex passages. Lore and setting notes are summarized and transformed.
