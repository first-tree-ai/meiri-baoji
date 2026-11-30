#!/usr/bin/env python3
"""Render a weekly exercise (or meal) plan PNG for 每日薄肌.

usage: python3 plan_card.py <out.png> [spec.json | -]

The spec is JSON built from this user's own plan (never reuse another person's data):
  {
    "title": "每周运动计划",
    "subtitle": ["3 次力量 + 2 次间歇", "第一阶段 · 草稿，可改"],
    "week": [{"day": "周一", "label": "腿", "kind": "legs"}, {"day": "周四", "label": "休息", "kind": "rest"}],
    "sessions": [
      {"day": "周一", "title": "腿日", "duration": "约 60 分钟", "kind": "legs",
       "rows": [{"name": "杠铃深蹲", "sets": "4 × 6-8", "tag": "前侧"}],
       "footer": "一句说明（可选）"}
    ],
    "rules_title": "怎么加量",
    "rules": ["每个动作做到次数上限、还留 2 次力气，下次加一点重量"],
    "footnote": "参考计划，不是医疗处方"
  }
Everything except "title" is optional. "kind" picks a color: legs, push, pull, cardio,
core, mobility, rest, meal, or any other word (falls back to a neutral color).
"""
# An HTML page drawn by the Cloud Computer's toolbox renderer (takumi); see _common.render_html.
import sys

from _common import FONTS, esc, read_spec, render_html

USAGE = __doc__

COLORS = {
    "legs": (214, 90, 49), "push": (52, 110, 190), "pull": (45, 140, 100), "cardio": (128, 80, 170),
    "core": (90, 90, 100), "mobility": (40, 150, 160), "meal": (230, 140, 50), "rest": (150, 150, 150),
}
DEFAULT = (110, 120, 140)
W, M = 1200, 48


def color(kind):
    return "rgb(%d,%d,%d)" % COLORS.get(str(kind or "").lower(), DEFAULT)


def week_html(spec, week):
    days = "".join(f"""<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:6px;height:130px;
        padding:12px 6px 0;border-radius:16px;background-color:{color(item.get("kind"))};color:#FFFFFF">
        <div style="font-size:24px">{esc(item.get("day", ""))}</div>
        <div style="display:flex;flex:1;align-items:center;font-size:26px;line-height:32px;text-align:center">
          {esc(item.get("label", ""))}</div></div>""" for item in week)
    return f"""<div style="display:flex;flex-direction:column;gap:20px">
      <div style="font-size:34px">{esc(spec.get("week_title", "一周安排"))}</div>
      <div style="display:flex;gap:12px">{days}</div></div>"""


def session_html(session):
    c = color(session.get("kind"))
    rows = ""
    for row in session.get("rows") or []:
        sets = (f'<div style="flex:1;font-size:27px">{esc(row["sets"])}</div>' if row.get("sets") else "")
        tag = (f"""<div style="display:flex;align-items:center;height:32px;padding:0 14px;border-radius:12px;
            background-color:{c};color:#FFFFFF;font-size:21px">{esc(row["tag"])}</div>""" if row.get("tag") else "")
        rows += f"""<div style="display:flex;align-items:center;gap:16px;min-height:46px">
          <div style="{"width:640px" if sets else "flex:1"};font-size:27px;line-height:46px">{esc(row.get("name", ""))}</div>
          {sets}{tag}</div>"""
    footer = (f'<div style="font-size:23px;line-height:34px;color:rgb(110,108,104);padding-top:8px">'
              f'{esc(session["footer"])}</div>' if session.get("footer") else "")
    duration = (f'<div style="font-size:26px">{esc(session["duration"])}</div>' if session.get("duration") else "")
    return f"""<div style="display:flex;flex-direction:column;border-radius:22px;background-color:#FFFFFF;overflow:hidden">
      <div style="display:flex;align-items:center;height:76px;padding:0 28px;background-color:{c};color:#FFFFFF">
        <div style="width:102px;font-size:30px">{esc(session.get("day", ""))}</div>
        <div style="flex:1;font-size:32px">{esc(session.get("title", ""))}</div>{duration}</div>
      <div style="display:flex;flex-direction:column;padding:16px 28px 16px 32px">{rows}{footer}</div></div>"""


def rules_html(spec, rules, footnote):
    items = "".join(f"""<div style="display:flex;gap:20px;font-size:24px;line-height:36px">
        <div style="width:12px;height:12px;margin-top:12px;border-radius:6px;background-color:{color("legs")}"></div>
        <div style="flex:1">{esc(rule)}</div></div>""" for rule in rules)
    foot = (f'<div style="font-size:20px;line-height:34px;color:rgb(110,108,104)">{esc(footnote)}</div>'
            if footnote else "")
    return f"""<div style="display:flex;flex-direction:column;gap:14px;padding:30px 32px;border-radius:22px;
        background-color:rgb(255,244,230)">
      <div style="font-size:34px;margin-bottom:12px">{esc(spec.get("rules_title", "要点"))}</div>{items}{foot}</div>"""


def main():
    spec = read_spec(sys.argv, USAGE)
    out = sys.argv[1]
    if not spec.get("title"):
        sys.exit("spec needs a title")
    subtitle = spec.get("subtitle") or []
    if isinstance(subtitle, str):
        subtitle = [subtitle]
    week = spec.get("week") or []
    rules = spec.get("rules") or []
    footnote = spec.get("footnote") or ""
    head = "".join(f'<div style="font-size:{30 if i == 0 else 26}px;line-height:48px;color:{"rgb(34,34,38)" if i == 0 else "rgb(110,108,104)"}">'
                   f"{esc(line)}</div>" for i, line in enumerate(subtitle))
    parts = [f"""<div style="display:flex;flex-direction:column;gap:14px">
        <div style="font-size:64px;line-height:1.3">{esc(spec["title"])}</div><div style="display:flex;flex-direction:column">{head}</div></div>"""]
    if week:
        parts.append(week_html(spec, week))
    parts += [session_html(s) for s in spec.get("sessions") or []]
    if rules or footnote:
        parts.append(rules_html(spec, rules, footnote))
    page = f"""<div style="display:flex;flex-direction:column;gap:24px;padding:48px {M}px 40px;
        background-color:rgb(246,243,236);color:rgb(34,34,38);font-family:{FONTS};line-height:1.4">{"".join(parts)}</div>"""
    render_html(page, out, W)
    print(out)


if __name__ == "__main__":
    main()
