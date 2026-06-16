#!/usr/bin/env python3
"""Render a compact Pokemon text adventure dashboard from campaign state.

Usage:
    python3 .agents/skills/pokemon-text-adventure/scripts/render_dashboard.py \
        pokemon-campaigns/<campaign>/state.json

The script writes:
    pokemon-campaigns/<campaign>/dashboard.md
    pokemon-campaigns/<campaign>/visual/dashboard.md
    pokemon-campaigns/<campaign>/visual/dashboard.svg
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
from pathlib import Path
from typing import Any


WIDTH = 1280
HEIGHT = 900

BLOCKED_STATUS_TOKENS = (
    "待开启",
    "待相遇",
    "遥远伏笔",
    "未揭示",
    "未发生",
    "远期",
    "未来",
    "隐藏",
    "幕后",
    "作者",
    "待触发",
)

COMPLETED_TASK_STATUS_TOKENS = (
    "已完成",
    "完成",
    "已解决",
    "解决",
    "已交付",
    "已结案",
    "结案",
    "已领取",
    "领取奖励",
    "已达成",
    "达成",
    "结束",
    "失败",
    "放弃",
    "取消",
    "关闭",
)

QUALITATIVE_TOKENS = (
    "陌生",
    "初识",
    "信任",
    "亲近",
    "默契",
    "精神",
    "稳定",
    "紧张",
    "疲惫",
    "警惕",
    "受伤",
    "恢复中",
    "低",
    "中",
    "高",
    "混乱",
    "兴奋",
)

MAJOR_EVENT_TOKENS = (
    "出发",
    "启程",
    "抵达",
    "离开",
    "领取",
    "入队",
    "离队",
    "捕获",
    "进化",
    "徽章",
    "道馆",
    "试炼",
    "大赛",
    "联盟",
    "胜利",
    "败北",
    "相遇",
    "约战",
    "危机",
    "揭示",
    "公开",
    "管制",
    "异常",
    "事故",
    "start",
    "depart",
    "arrive",
    "arrival",
    "leave",
    "receive",
    "join",
    "capture",
    "evolve",
    "evolution",
    "badge",
    "gym",
    "trial",
    "contest",
    "league",
    "victory",
    "defeat",
    "meet",
    "encounter",
    "challenge",
    "crisis",
    "reveal",
    "public",
    "incident",
    "rescue",
    "rocket",
)

MINOR_EVENT_TOKENS = (
    "试探",
    "打断",
    "压制",
    "回合",
    "假动作",
    "节奏点",
    "继续施压",
    "叫声",
    "念力",
)

VISIBLE_STATUS_TOKENS = ("当前", "待发生", "Current", "Upcoming")
CURRENT_STATUS_TOKENS = ("当前", "Current")
UI_TEXT = {
    "zh-CN": {
        "empty": "暂无",
        "slot": "位",
        "pokemon": "宝可梦",
        "bond": "羁绊",
        "condition": "状况",
        "moves": "招式",
        "empty_slot": "空位",
        "standby": "待命",
        "character": "角色",
        "trainer": "训练家",
        "from": "来自",
        "goal": "目标",
        "location": "地点",
        "party": "队伍",
        "progress": "进度",
        "badge_progress": "徽章/试炼/大赛",
        "main": "主线",
        "side": "支线",
        "requests": "委托",
        "mysteries": "谜团",
        "event_chain": "事件链",
        "world": "世界",
        "rival": "劲敌",
        "rival_progress": "劲敌动向",
        "news": "新闻",
        "consequences": "当前后果",
        "updated": "更新时间",
        "gender": "性别",
        "milestones": "重大事件",
        "quests": "任务",
        "requests_mysteries": "委托 / 谜团",
        "world_panel": "世界动态",
        "unknown_update": "未更新",
    },
    "en-US": {
        "empty": "None",
        "slot": "Slot",
        "pokemon": "Pokemon",
        "bond": "Bond",
        "condition": "Condition",
        "moves": "Moves",
        "empty_slot": "Empty",
        "standby": "Standby",
        "character": "Character",
        "trainer": "Trainer",
        "from": "From",
        "goal": "Goal",
        "location": "Location",
        "party": "Party",
        "progress": "Progress",
        "badge_progress": "Badges / Trials / Contests",
        "main": "Main",
        "side": "Side",
        "requests": "Requests",
        "mysteries": "Mysteries",
        "event_chain": "Event Chain",
        "world": "World",
        "rival": "Rival",
        "rival_progress": "Rival Updates",
        "news": "News",
        "consequences": "Current Consequences",
        "updated": "Updated",
        "gender": "Gender",
        "milestones": "Milestones",
        "quests": "Quests",
        "requests_mysteries": "Requests / Mysteries",
        "world_panel": "World",
        "unknown_update": "Not updated",
    },
}
BADGE_THEMES = {
    "一般": ("#cbd5e1", "普", "normal"),
    "火": ("#fb923c", "火", "fire"),
    "水": ("#38bdf8", "水", "water"),
    "草": ("#22c55e", "草", "grass"),
    "电": ("#facc15", "电", "electric"),
    "冰": ("#67e8f9", "冰", "ice"),
    "格斗": ("#ef4444", "拳", "fighting"),
    "毒": ("#a855f7", "毒", "poison"),
    "地面": ("#d97706", "地", "ground"),
    "飞行": ("#60a5fa", "飞", "flying"),
    "超能": ("#ec4899", "念", "psychic"),
    "虫": ("#84cc16", "虫", "bug"),
    "岩石": ("#a38c59", "岩", "rock"),
    "幽灵": ("#7c3aed", "幽", "ghost"),
    "龙": ("#6366f1", "龙", "dragon"),
    "恶": ("#57534e", "恶", "dark"),
    "钢": ("#94a3b8", "钢", "steel"),
    "妖精": ("#f9a8d4", "妖", "fairy"),
}
DEFAULT_BADGE_THEME = ("#facc15", "徽", "badge")
DEFAULT_BADGE_PLANS = {
    "关都": [
        {"slot": 1, "title": "灰色徽章", "type": "岩石", "gym": "深灰道馆", "city": "深灰市"},
        {"slot": 2, "title": "蓝色徽章", "type": "水", "gym": "华蓝道馆", "city": "华蓝市"},
        {"slot": 3, "title": "橙色徽章", "type": "电", "gym": "枯叶道馆", "city": "枯叶市"},
        {"slot": 4, "title": "彩虹徽章", "type": "草", "gym": "彩虹道馆", "city": "彩虹市"},
        {"slot": 5, "title": "粉红徽章", "type": "毒", "gym": "浅红道馆", "city": "浅红市"},
        {"slot": 6, "title": "金色徽章", "type": "超能", "gym": "金黄道馆", "city": "金黄市"},
        {"slot": 7, "title": "深红徽章", "type": "火", "gym": "红莲道馆", "city": "红莲镇"},
        {"slot": 8, "title": "绿色徽章", "type": "地面", "gym": "常磐道馆", "city": "常磐市"},
    ],
    "城都": [
        {"slot": 1, "title": "飞翼徽章", "type": "飞行", "gym": "桔梗道馆", "city": "桔梗市"},
        {"slot": 2, "title": "昆虫徽章", "type": "虫", "gym": "桧皮道馆", "city": "桧皮镇"},
        {"slot": 3, "title": "正式徽章", "type": "一般", "gym": "满金道馆", "city": "满金市"},
        {"slot": 4, "title": "魅影徽章", "type": "幽灵", "gym": "缘朱道馆", "city": "缘朱市"},
        {"slot": 5, "title": "打击徽章", "type": "格斗", "gym": "湛蓝道馆", "city": "湛蓝市"},
        {"slot": 6, "title": "钢铁徽章", "type": "钢", "gym": "浅葱道馆", "city": "浅葱市"},
        {"slot": 7, "title": "冰雪徽章", "type": "冰", "gym": "卡吉道馆", "city": "卡吉镇"},
        {"slot": 8, "title": "升龙徽章", "type": "龙", "gym": "烟墨道馆", "city": "烟墨市"},
    ],
}
BADGE_ASSET_DIR = Path(__file__).resolve().parents[1] / "assets" / "badges"
BADGE_ASSET_EXTENSIONS = (".svg", ".png", ".webp", ".jpg", ".jpeg")
BADGE_MIME_TYPES = {
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".webp": "image/webp",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}
BADGE_DATA_URI_CACHE: dict[str, str | None] = {}

SENTENCE_SPLIT_RE = re.compile(r"[。；;，,！？!?]\s*")
NUMERIC_BOND_RE = re.compile(r"\s*(?:/|／|:|：)\s*\d+.*$")


def language(state: dict[str, Any]) -> str:
    return "en-US" if state.get("language") == "en-US" else "zh-CN"


def ui(lang: str, key: str) -> str:
    return UI_TEXT.get(lang, UI_TEXT["zh-CN"]).get(key, UI_TEXT["zh-CN"].get(key, key))


def raw_text(value: Any, default: str = "-") -> str:
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip() or default
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        parts = [raw_text(item, "") for item in value]
        parts = [part for part in parts if part]
        return "、".join(parts) if parts else default
    if isinstance(value, dict):
        for key in ("title", "name", "status", "summary", "text", "description"):
            if key in value:
                return raw_text(value[key], default)
    return str(value)


def items(
    value: Any,
    limit: int | None = None,
    visible_only: bool = False,
    extra_blocked: tuple[str, ...] = (),
) -> list[Any]:
    if not value:
        result: list[Any] = []
    elif isinstance(value, list):
        result = value
    else:
        result = [value]
    if visible_only:
        result = [item for item in result if is_visible(item, extra_blocked)]
    return result[:limit] if limit is not None else result


def is_visible(value: Any, extra_blocked: tuple[str, ...] = ()) -> bool:
    if not isinstance(value, dict):
        return bool(raw_text(value, ""))
    searchable = " ".join(
        raw_text(value.get(key), "")
        for key in ("status", "visibility", "phase", "title", "name")
    )
    blocked = BLOCKED_STATUS_TOKENS + extra_blocked
    return not any(token in searchable for token in blocked)


def is_completed_task(value: Any) -> bool:
    if not isinstance(value, dict):
        return False
    searchable = " ".join(
        raw_text(value.get(key), "")
        for key in ("status", "phase", "visibility", "result")
    )
    if "未完成" in searchable or "待完成" in searchable:
        return False
    return any(token in searchable for token in COMPLETED_TASK_STATUS_TOKENS)


def compact_phrase(value: Any, max_chars: int = 18, default: str = "-") -> str:
    text = raw_text(value, "")
    if not text:
        return default
    text = NUMERIC_BOND_RE.sub("", text).strip()
    text = SENTENCE_SPLIT_RE.split(text, 1)[0].strip() or text.strip()
    text = re.sub(r"\s+", " ", text)
    if len(text) > max_chars:
        return text[: max_chars - 1] + "..."
    return text


def qualitative(value: Any, default: str = "-") -> str:
    original = raw_text(value, "")
    if "压力" in original or "压迫" in original:
        return "紧张"
    for token in QUALITATIVE_TOKENS:
        if token in original:
            return token
    text = compact_phrase(value, 12, default)
    text = NUMERIC_BOND_RE.sub("", text).strip()
    if re.fullmatch(r"\d+", text):
        return default
    return text or default


def tags(value: Any, limit: int = 3) -> list[str]:
    if not isinstance(value, dict):
        return []
    raw_tags = value.get("tags") or value.get("keywords") or []
    if isinstance(raw_tags, str):
        raw_tags = [raw_tags]
    return [compact_phrase(tag, 8, "") for tag in raw_tags if compact_phrase(tag, 8, "")][:limit]


def visible_status(value: Any) -> str:
    status = compact_phrase(value, 8, "")
    return status if status in VISIBLE_STATUS_TOKENS else ""


def is_current(value: Any) -> bool:
    return isinstance(value, dict) and visible_status(value.get("status")) in CURRENT_STATUS_TOKENS


def current_first(values: list[Any]) -> list[Any]:
    return sorted(values, key=lambda value: 0 if is_current(value) else 1)


def label(value: Any, max_chars: int = 22, include_status: bool = True) -> str:
    if isinstance(value, dict):
        title = compact_phrase(value.get("title") or value.get("name") or value.get("summary"), max_chars)
        status = visible_status(value.get("status"))
        parts = [title]
        if include_status and status:
            parts.append(status)
        return " · ".join(part for part in parts if part)
    return compact_phrase(value, max_chars)


def md_label(value: Any, max_chars: int = 22, include_status: bool = True) -> str:
    if isinstance(value, dict):
        title = html.escape(compact_phrase(value.get("title") or value.get("name") or value.get("summary"), max_chars))
        status = visible_status(value.get("status"))
        parts = [title]
        if include_status and status:
            if status in CURRENT_STATUS_TOKENS:
                parts.append(f'<span style="color:#ef4444;font-weight:700">{html.escape(status)}</span>')
            else:
                parts.append(html.escape(status))
        return " · ".join(part for part in parts if part)
    return html.escape(compact_phrase(value, max_chars))


def is_major(value: Any) -> bool:
    if not is_visible(value):
        return False
    if not isinstance(value, dict):
        return any(token in raw_text(value, "") for token in MAJOR_EVENT_TOKENS)
    searchable = " ".join(
        raw_text(value.get(key), "")
        for key in ("title", "name", "status", "tags", "keywords")
    )
    searchable_fold = searchable.casefold()
    if any(token in searchable or token.casefold() in searchable_fold for token in MINOR_EVENT_TOKENS):
        return False
    return any(token in searchable or token.casefold() in searchable_fold for token in MAJOR_EVENT_TOKENS)


def major_items(value: Any, limit: int | None = None) -> list[Any]:
    result = current_first([item for item in items(value, visible_only=True) if is_major(item)])
    return result[:limit] if limit is not None else result


def escape(value: Any) -> str:
    return html.escape(raw_text(value), quote=True)


def md_bullets(
    values: Any,
    empty: str = "暂无",
    limit: int = 5,
    extra_blocked: tuple[str, ...] = (),
    major_only: bool = False,
    hide_completed: bool = False,
) -> str:
    source = major_items(values) if major_only else items(values, visible_only=True, extra_blocked=extra_blocked)
    if hide_completed:
        source = [value for value in source if not is_completed_task(value)]
    source = current_first(source)
    rows = [
        f"- {md_label(value, 28)}"
        for value in source[:limit]
    ]
    return "\n".join(rows) if rows else f"- {empty}"


def progress_values(progress: dict[str, Any]) -> list[Any]:
    return (
        items(progress.get("badges"), visible_only=True)
        + items(progress.get("trials"), visible_only=True)
        + items(progress.get("contest_ranks"), visible_only=True)
    )


def badge_theme(value: Any) -> tuple[str, str, str]:
    if not isinstance(value, dict):
        return DEFAULT_BADGE_THEME
    searchable = raw_text(
        [
            value.get("type"),
            value.get("theme"),
            value.get("element"),
            value.get("title"),
            value.get("name"),
            value.get("tags"),
            value.get("keywords"),
        ],
        "",
    )
    for token, theme in BADGE_THEMES.items():
        if token in searchable:
            return theme
    return DEFAULT_BADGE_THEME


def badge_data_uri(slug: str) -> str | None:
    if slug in BADGE_DATA_URI_CACHE:
        return BADGE_DATA_URI_CACHE[slug]
    for ext in BADGE_ASSET_EXTENSIONS:
        path = BADGE_ASSET_DIR / f"{slug}{ext}"
        if path.exists():
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            BADGE_DATA_URI_CACHE[slug] = f"data:{BADGE_MIME_TYPES[ext]};base64,{encoded}"
            return BADGE_DATA_URI_CACHE[slug]
    BADGE_DATA_URI_CACHE[slug] = None
    return None


def pokemon_type_values(mon: dict[str, Any], limit: int = 2) -> list[tuple[str, str, str]]:
    raw_values: list[Any] = []
    for key in ("type", "types", "theme", "element", "tags", "keywords"):
        value = mon.get(key)
        if isinstance(value, list):
            raw_values.extend(value)
        elif value:
            raw_values.append(value)

    seen: set[str] = set()
    result: list[tuple[str, str, str]] = []
    for raw_value in raw_values:
        fill, icon, slug = badge_theme({"type": raw_value})
        if slug == DEFAULT_BADGE_THEME[2] or slug in seen:
            continue
        seen.add(slug)
        result.append((fill, icon, slug))
        if len(result) >= limit:
            break
    return result


def type_icons(mon: dict[str, Any], x: int, y: int) -> str:
    out = []
    for idx, (fill, icon, slug) in enumerate(pokemon_type_values(mon)):
        icon_x = x + idx * 22
        data_uri = badge_data_uri(slug)
        if data_uri:
            out.append(
                f'<image href="{data_uri}" x="{icon_x}" y="{y - 16}" width="18" height="18" '
                f'class="type-icon" preserveAspectRatio="xMidYMid meet"/>'
            )
        else:
            out.append(f'<circle cx="{icon_x + 9}" cy="{y - 7}" r="8" class="type-dot" fill="{html.escape(fill)}"/>')
            out.append(f'<text x="{icon_x + 9}" y="{y - 3}" text-anchor="middle" class="type-dot-text">{html.escape(icon)}</text>')
    return "\n".join(out)


def badge_short_label(value: Any) -> str:
    if isinstance(value, dict):
        text = raw_text(value.get("title") or value.get("name"), "")
    else:
        text = raw_text(value, "")
    text = text.replace("徽章", "").strip()
    if not text:
        return "徽章"
    return text[:3]


def badge_plan_values(progress: dict[str, Any], region: Any) -> list[Any]:
    plan = items(progress.get("badge_plan"))
    if not plan:
        region_text = raw_text(region, "")
        for region_name, default_plan in DEFAULT_BADGE_PLANS.items():
            if region_name in region_text:
                plan = default_plan
                break
    return plan[:8]


def earned_badge_for_slot(values: list[Any], idx: int) -> Any | None:
    slot = idx + 1
    for value in values:
        if isinstance(value, dict) and raw_text(value.get("slot"), "") == str(slot):
            return value
    return values[idx] if idx < len(values) else None


def party_rows(party: list[Any]) -> str:
    lang = "zh-CN"
    return party_rows_for_language(party, lang)


def party_rows_for_language(party: list[Any], lang: str) -> str:
    rows = [
        f"| {ui(lang, 'slot')} | {ui(lang, 'pokemon')} | {ui(lang, 'bond')} | {ui(lang, 'condition')} | {ui(lang, 'moves')} |",
        "| --- | --- | --- | --- | --- |",
    ]
    for idx in range(6):
        mon = party[idx] if idx < len(party) else {}
        if not isinstance(mon, dict):
            mon = {"name": mon}
        rows.append(
            "| {slot} | {name} | {bond} | {condition} | {moves} |".format(
                slot=idx + 1,
                name=compact_phrase(mon.get("name"), 12, ui(lang, "empty_slot")),
                bond=qualitative(mon.get("bond")),
                condition=qualitative(mon.get("condition")),
                moves=compact_phrase(mon.get("known_moves") or mon.get("moves"), 24),
            )
        )
    return "\n".join(rows)


def compact_markdown(state: dict[str, Any]) -> str:
    lang = language(state)
    trainer = state.get("trainer", {})
    rival = state.get("rival", {})
    progress = state.get("progress", {})
    quests = state.get("quests", {})
    world = state.get("world", {})
    progress_line = "、".join(label(value, 10, include_status=False) for value in progress_values(progress)) or ui(lang, "empty")
    origin = trainer.get("hometown") or trainer.get("origin") or state.get("region")

    return f"""# {compact_phrase(state.get("campaign_name"), 32, "Pokemon Campaign")}

## {ui(lang, 'character')}

- **{ui(lang, 'trainer')}:** {compact_phrase(trainer.get("name"), 12)} / {compact_phrase(trainer.get("gender") or trainer.get("pronouns"), 8)}
- **{ui(lang, 'from')}:** {compact_phrase(origin, 18)}
- **{ui(lang, 'goal')}:** {compact_phrase(trainer.get("goal"), 18)}
- **{ui(lang, 'location')}:** {compact_phrase(state.get("region"), 8)} / {compact_phrase(trainer.get("current_location"), 22)}

## {ui(lang, 'party')}

{party_rows_for_language(items(state.get("party")), lang)}

## {ui(lang, 'progress')}

- **{ui(lang, 'badge_progress')}:** {progress_line}
- **{ui(lang, 'main')}:**
{md_bullets(quests.get("main"), empty=ui(lang, "empty"), limit=3, hide_completed=True)}
- **{ui(lang, 'side')}:**
{md_bullets(quests.get("side"), empty=ui(lang, "empty"), limit=3, hide_completed=True)}
- **{ui(lang, 'requests')}:**
{md_bullets(quests.get("commissions"), empty=ui(lang, "empty"), limit=2, hide_completed=True)}
- **{ui(lang, 'mysteries')}:**
{md_bullets(quests.get("mysteries"), empty=ui(lang, "empty"), limit=2, extra_blocked=("传闻",), hide_completed=True)}

## {ui(lang, 'event_chain')}

{md_bullets(state.get("event_chain"), empty=ui(lang, "empty"), limit=5, major_only=True)}

## {ui(lang, 'world')}

- **{ui(lang, 'rival')}:** {compact_phrase(rival.get("name"), 10)} / {compact_phrase(rival.get("relationship"), 18)}
- **{ui(lang, 'rival_progress')}:**
{md_bullets(rival.get("progress"), empty=ui(lang, "empty"), limit=2, major_only=True)}
- **{ui(lang, 'news')}:**
{md_bullets(world.get("news"), empty=ui(lang, "empty"), limit=3, major_only=True)}
- **{ui(lang, 'consequences')}:**
{md_bullets(world.get("pending_consequences"), empty=ui(lang, "empty"), limit=3, major_only=True)}

{ui(lang, 'updated')}: {compact_phrase(state.get("last_updated"), 24)}
"""


def svg_text(x: int, y: int, value: Any, cls: str = "body", max_chars: int = 24) -> str:
    return f'<text x="{x}" y="{y}" class="{cls}">{html.escape(compact_phrase(value, max_chars))}</text>'


def svg_label_text(x: int, y: int, value: Any, cls: str = "body", max_chars: int = 28) -> str:
    if isinstance(value, dict):
        title = html.escape(compact_phrase(value.get("title") or value.get("name") or value.get("summary"), max_chars))
        status = visible_status(value.get("status"))
        if status:
            status_cls = "status-current" if status in CURRENT_STATUS_TOKENS else "status-visible"
            return (
                f'<text x="{x}" y="{y}" class="{cls}">'
                f'<tspan>- {title}</tspan>'
                f'<tspan class="{status_cls}"> · {html.escape(status)}</tspan>'
                f'</text>'
            )
        return f'<text x="{x}" y="{y}" class="{cls}">- {title}</text>'
    return svg_text(x, y, f"- {label(value, max_chars)}", cls, max_chars + 4)


def svg_field(x: int, y: int, key: str, value: Any, max_chars: int = 24, value_cls: str = "field-value") -> str:
    value_text = html.escape(compact_phrase(value, max_chars))
    key_text = html.escape(key)
    return (
        f'<text x="{x}" y="{y}">'
        f'<tspan class="field-label">{key_text}</tspan>'
        f'<tspan class="{value_cls}"> {value_text}</tspan>'
        f'</text>'
    )


def panel(x: int, y: int, w: int, h: int, title: str) -> str:
    return f"""
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="panel"/>
<text x="{x + 18}" y="{y + 34}" class="panel-title">{html.escape(title)}</text>
<line x1="{x + 16}" y1="{y + 48}" x2="{x + w - 16}" y2="{y + 48}" class="divider"/>
"""


def mini_divider(x: int, y: int, w: int) -> str:
    return f'<line x1="{x}" y1="{y}" x2="{x + w}" y2="{y}" class="mini-divider"/>'


def list_block(
    x: int,
    y: int,
    values: Any,
    limit: int,
    max_chars: int = 28,
    line_h: int = 28,
    extra_blocked: tuple[str, ...] = (),
    hide_completed: bool = False,
) -> str:
    out = []
    current_y = y
    visible = items(values, visible_only=True, extra_blocked=extra_blocked)
    if hide_completed:
        visible = [value for value in visible if not is_completed_task(value)]
    visible = current_first(visible)
    visible = visible[:limit]
    if not visible:
        return svg_text(x, current_y, "暂无", "muted", 10)
    for value in visible:
        out.append(svg_label_text(x, current_y, value, "body", max_chars))
        current_y += line_h
    return "\n".join(out)


def major_list_block(
    x: int,
    y: int,
    values: Any,
    limit: int,
    max_chars: int = 28,
    line_h: int = 28,
    columns: int = 1,
    column_w: int = 260,
) -> str:
    out = []
    visible = major_items(values, limit)
    if not visible:
        return svg_text(x, y, "暂无", "muted", 10)
    columns = max(1, columns)
    rows_per_column = (len(visible) + columns - 1) // columns
    for idx, value in enumerate(visible):
        col = idx // rows_per_column
        row = idx % rows_per_column
        out.append(svg_label_text(x + col * column_w, y + row * line_h, value, "body", max_chars))
    return "\n".join(out)


def badge_slots(progress: dict[str, Any], region: Any = None) -> str:
    values = progress_values(progress)
    plan = badge_plan_values(progress, region)
    out = []
    start_x = 392
    start_y = 215
    gap_x = 64
    gap_y = 52
    asset_size = 48
    empty_radius = 20
    for idx in range(8):
        col = idx % 4
        row = idx // 4
        x = start_x + col * gap_x
        y = start_y + row * gap_y
        earned = earned_badge_for_slot(values, idx)
        planned = plan[idx] if idx < len(plan) else None
        if earned is not None:
            fill, icon, slug = badge_theme(earned)
            data_uri = badge_data_uri(slug)
            if data_uri:
                out.append(
                    f'<image href="{data_uri}" x="{x - asset_size // 2}" y="{y - asset_size // 2}" width="{asset_size}" height="{asset_size}" '
                    f'class="badge-asset" preserveAspectRatio="xMidYMid meet"/>'
                )
            else:
                points = " ".join(
                    [
                        f"{x},{y - 19}",
                        f"{x + 17},{y - 9}",
                        f"{x + 17},{y + 10}",
                        f"{x},{y + 20}",
                        f"{x - 17},{y + 10}",
                        f"{x - 17},{y - 9}",
                    ]
                )
                out.append(f'<polygon points="{points}" class="badge filled" fill="{html.escape(fill)}"/>')
                out.append(f'<text x="{x}" y="{y + 5}" text-anchor="middle" class="badge-icon">{html.escape(icon)}</text>')
        elif planned is not None:
            fill, icon, slug = badge_theme(planned)
            data_uri = badge_data_uri(slug)
            if data_uri:
                out.append(
                    f'<image href="{data_uri}" x="{x - asset_size // 2}" y="{y - asset_size // 2}" width="{asset_size}" height="{asset_size}" '
                    f'class="badge-placeholder" preserveAspectRatio="xMidYMid meet"/>'
                )
            else:
                out.append(f'<text x="{x}" y="{y + 5}" text-anchor="middle" class="badge-placeholder-text">{html.escape(icon)}</text>')
        else:
            out.append(f'<circle cx="{x}" cy="{y}" r="{empty_radius}" class="badge empty"/>')
            out.append(f'<text x="{x}" y="{y + 5}" text-anchor="middle" class="badge-text">{idx + 1}</text>')
    return "\n".join(out)


def party_tiles(party: list[Any], x0: int, y0: int, lang: str = "zh-CN") -> str:
    out = []
    for idx in range(6):
        col = idx % 2
        row = idx // 2
        x = x0 + col * 282
        y = y0 + row * 74
        mon = party[idx] if idx < len(party) else {}
        if not isinstance(mon, dict):
            mon = {"name": mon}
        filled = bool(mon)
        name = compact_phrase(mon.get("name"), 10, f"{ui(lang, 'empty_slot')} {idx + 1}")
        icon_x = x + 22 + min(len(name) * 15, 122)
        out.append(f'<rect x="{x}" y="{y}" width="270" height="64" rx="8" class="party-tile {"filled" if filled else "empty"}"/>')
        out.append(svg_text(x + 14, y + 22, name, "tile-title", 10))
        if filled:
            out.append(type_icons(mon, icon_x, y + 22))
        out.append(svg_text(x + 14, y + 43, f"{ui(lang, 'bond')} {qualitative(mon.get('bond'))}", "tile-body", 14))
        out.append(svg_text(x + 142, y + 43, qualitative(mon.get("condition"), ui(lang, "standby")), "tile-body", 10))
        out.append(svg_text(x + 14, y + 59, mon.get("known_moves") or mon.get("moves"), "tiny", 34))
    return "\n".join(out)


def quest_column(
    x: int,
    y: int,
    title: str,
    values: Any,
    limit: int,
    extra_blocked: tuple[str, ...] = (),
    hide_completed: bool = True,
) -> str:
    return "\n".join(
        [
            svg_text(x, y, title, "section-label", 8),
            list_block(x + 8, y + 30, values, limit, 24, 30, extra_blocked, hide_completed),
        ]
    )


def render_svg(state: dict[str, Any]) -> str:
    lang = language(state)
    trainer = state.get("trainer", {})
    rival = state.get("rival", {})
    progress = state.get("progress", {})
    quests = state.get("quests", {})
    world = state.get("world", {})
    visible_world = current_first(
        major_items(rival.get("progress"), 2)
        + major_items(world.get("news"), 3)
        + major_items(world.get("pending_consequences"), 2)
    )
    trainer_name = compact_phrase(trainer.get("name"), 12)
    origin = trainer.get("hometown") or trainer.get("origin") or state.get("region")
    progress_count = len(progress_values(progress))

    title = compact_phrase(state.get("campaign_name"), 28, "Pokemon Campaign")
    subtitle = " / ".join(
        value
        for value in [
            compact_phrase(state.get("region"), 8, ""),
            compact_phrase(trainer.get("current_location"), 20, ""),
            compact_phrase(world.get("time_of_day"), 8, ""),
        ]
        if value
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
<style>
  .bg {{ fill: #101827; }}
  .header {{ fill: #172033; }}
  .panel {{ fill: #1f2937; stroke: #64748b; stroke-width: 1.4; }}
  .divider {{ stroke: #475569; stroke-width: 1; }}
  .mini-divider {{ stroke: #334155; stroke-width: 1; }}
  .title {{ fill: #f8fafc; font: 700 34px Arial, sans-serif; }}
  .subtitle {{ fill: #cbd5e1; font: 16px Arial, sans-serif; }}
  .panel-title {{ fill: #facc15; font: 700 18px Arial, sans-serif; }}
  .section-label {{ fill: #93c5fd; font: 700 15px Arial, sans-serif; }}
  .body {{ fill: #e5e7eb; font: 15px Arial, sans-serif; }}
  .field-label {{ fill: #f8fafc; font: 700 15px Arial, sans-serif; }}
  .field-value {{ fill: #e5e7eb; font: 15px Arial, sans-serif; }}
  .field-muted {{ fill: #94a3b8; font: 15px Arial, sans-serif; }}
  .status-current {{ fill: #ef4444; font-weight: 700; }}
  .status-visible {{ fill: #e5e7eb; }}
  .muted {{ fill: #94a3b8; font: 15px Arial, sans-serif; }}
  .tiny {{ fill: #cbd5e1; font: 12px Arial, sans-serif; }}
  .tile-title {{ fill: #f8fafc; font: 700 15px Arial, sans-serif; }}
  .tile-body {{ fill: #dbeafe; font: 13px Arial, sans-serif; }}
  .type-icon {{ opacity: 0.98; }}
  .type-dot {{ stroke: #f8fafc; stroke-width: 1; }}
  .type-dot-text {{ fill: #111827; font: 700 8px Arial, sans-serif; }}
  .party-tile {{ stroke: #475569; stroke-width: 1; }}
  .party-tile.filled {{ fill: #27364f; }}
  .party-tile.empty {{ fill: #182235; }}
  .badge.filled {{ stroke: #fef3c7; stroke-width: 2; }}
  .badge.empty {{ fill: #334155; stroke: #64748b; stroke-width: 1.5; }}
  .badge-shine {{ fill: #ffffff; opacity: 0.55; }}
  .badge-placeholder {{ filter: url(#badge-placeholder-filter); }}
  .badge-icon {{ fill: #111827; stroke: #f8fafc; stroke-width: 0.6; paint-order: stroke; font: 700 14px Arial, sans-serif; }}
  .badge-label {{ fill: #cbd5e1; font: 10px Arial, sans-serif; }}
  .badge-placeholder-text {{ fill: #020617; stroke: #f8fafc; stroke-width: 1.2; paint-order: stroke; font: 700 18px Arial, sans-serif; }}
  .badge-text {{ fill: #111827; font: 700 10px Arial, sans-serif; }}
</style>
<defs>
  <filter id="badge-placeholder-filter" x="-35%" y="-35%" width="170%" height="170%" color-interpolation-filters="sRGB">
    <feMorphology in="SourceAlpha" operator="dilate" radius="1.15" result="outline"/>
    <feFlood flood-color="#f8fafc" result="white"/>
    <feComposite in="white" in2="outline" operator="in" result="whiteOutline"/>
    <feColorMatrix in="SourceAlpha" type="matrix" values="0 0 0 0 0.008 0 0 0 0 0.024 0 0 0 0 0.09 0 0 0 1 0" result="blackShape"/>
    <feMerge>
      <feMergeNode in="whiteOutline"/>
      <feMergeNode in="blackShape"/>
    </feMerge>
  </filter>
</defs>
<rect width="{WIDTH}" height="{HEIGHT}" class="bg"/>
<rect x="32" y="28" width="1216" height="76" rx="12" class="header"/>
<text x="58" y="76" class="title">{html.escape(title)}</text>
<text x="850" y="56" class="subtitle">{html.escape(compact_phrase(state.get("last_updated"), 24, ui(lang, "unknown_update")))}</text>
<text x="850" y="82" class="subtitle">{html.escape(subtitle)}</text>

{panel(32, 126, 286, 180, f"{ui(lang, 'trainer')}（{trainer_name}）" if lang == "zh-CN" else f"{ui(lang, 'trainer')} ({trainer_name})")}
{svg_field(56, 202, ui(lang, 'gender'), trainer.get('gender') or trainer.get('pronouns'), 8)}
{svg_field(56, 230, ui(lang, 'from'), origin, 14)}
{svg_field(56, 258, ui(lang, 'goal'), trainer.get('goal'), 13)}
{svg_field(56, 286, ui(lang, 'location'), trainer.get('current_location'), 14)}

{panel(342, 126, 292, 180, f"{ui(lang, 'progress')}（{progress_count}/8）" if lang == "zh-CN" else f"{ui(lang, 'progress')} ({progress_count}/8)")}
{badge_slots(progress, state.get('region'))}

{panel(660, 126, 588, 180, ui(lang, 'milestones'))}
{major_list_block(684, 204, state.get('event_chain'), 4, 24, 30, 2, 270)}

{panel(32, 330, 596, 286, ui(lang, 'party'))}
{party_tiles(items(state.get('party')), 54, 394, lang)}

{panel(652, 330, 596, 286, ui(lang, 'quests'))}
{quest_column(676, 410, ui(lang, 'main'), quests.get('main'), 3)}
{quest_column(970, 410, ui(lang, 'side'), quests.get('side'), 3)}

{panel(32, 640, 596, 218, ui(lang, 'requests_mysteries'))}
{quest_column(56, 720, ui(lang, 'requests'), quests.get('commissions'), 3)}
{quest_column(350, 720, ui(lang, 'mysteries'), quests.get('mysteries') or state.get('known_information', {}).get('mysteries'), 3, ("传闻",))}

{panel(652, 640, 596, 218, ui(lang, 'world_panel'))}
{svg_field(676, 720, ui(lang, 'rival'), f"{compact_phrase(rival.get('name'), 10)} / {compact_phrase(rival.get('relationship'), 16)}", 38)}
{major_list_block(676, 754, visible_world, 6, 25, 30, 2, 276)}
</svg>
"""


def render_visual_markdown(state: dict[str, Any]) -> str:
    campaign = compact_phrase(state.get("campaign_name"), 32, "Pokemon Campaign")
    fallback = compact_markdown(state).split("\n", 2)[2]
    return f"""# {campaign}

![Dashboard](dashboard.svg)

{fallback}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Pokemon campaign dashboard files.")
    parser.add_argument("state", help="Path to campaign state.json")
    args = parser.parse_args()

    state_path = Path(args.state).resolve()
    if not state_path.exists():
        raise SystemExit(f"state file not found: {state_path}")

    with state_path.open("r", encoding="utf-8") as handle:
        state = json.load(handle)

    campaign_dir = state_path.parent
    visual_dir = campaign_dir / "visual"
    visual_dir.mkdir(parents=True, exist_ok=True)

    root_md = compact_markdown(state)
    visual_md = render_visual_markdown(state)
    svg = render_svg(state)

    (campaign_dir / "dashboard.md").write_text(root_md, encoding="utf-8")
    (visual_dir / "dashboard.md").write_text(visual_md, encoding="utf-8")
    (visual_dir / "dashboard.svg").write_text(svg, encoding="utf-8")

    print(f"wrote {campaign_dir / 'dashboard.md'}")
    print(f"wrote {visual_dir / 'dashboard.md'}")
    print(f"wrote {visual_dir / 'dashboard.svg'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
