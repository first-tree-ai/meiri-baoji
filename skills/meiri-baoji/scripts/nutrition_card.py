#!/usr/bin/env python3
"""Render a meal nutrition card PNG for 每日薄肌.

usage: python3 nutrition_card.py <out.png> [spec.json | -]

The spec is JSON (from a file, or stdin when '-' or omitted):
  {"meal": "午餐", "kcal": "550-650", "protein": "30-40", "carb": "60-75",
   "fat": "18-25", "fiber": "6-9", "tip": "一句最值得做的具体建议", "note": "估算值"}
Values are strings so ranges stay ranges. Only "meal" and "kcal" are required; missing
nutrients show "—". The card never shows scores or good/bad labels.
"""
# An HTML page drawn by the Cloud Computer's toolbox renderer (takumi); see _common.render_html.
import sys

from _common import FONTS, esc, read_spec, render_html

USAGE = __doc__
W = 900
CELLS = (("蛋白质", "protein", "#E85D5D"), ("碳水", "carb", "#E0A526"), ("脂肪", "fat", "#4A9BD9"),
         ("纤维", "fiber", "#4CAF7A"))


def main():
    spec = read_spec(sys.argv, USAGE)
    out = sys.argv[1]
    if not spec.get("meal") or not spec.get("kcal"):
        sys.exit("spec needs at least meal and kcal")
    cells = ""
    for label, key, color in CELLS:
        value = str(spec.get(key) or "—")
        size = 44 if len(value) <= 5 else 36 if len(value) <= 7 else 28
        unit = '<div style="font-size:24px;color:#777777;margin-left:4px">g</div>' if value != "—" else ""
        cells += f'''<div style="flex:1;display:flex;flex-direction:column;gap:14px;height:150px;padding:14px 18px;
            background-color:#FAFAFA;border:3px solid {color};border-radius:22px">
          <div style="font-size:28px;color:#555555">{label}</div>
          <div style="display:flex;align-items:baseline"><div style="font-size:{size}px;color:{color}">{esc(value)}</div>
            {unit}</div></div>'''
    tip = f'''<div style="display:flex;flex-direction:column;gap:12px;padding-top:20px;border-top:2px solid #EADBCB">
        <div style="font-size:26px;color:#FF8A4C">建议</div>
        <div style="font-size:32px;line-height:46px;color:#333333;display:block;-webkit-line-clamp:4;
          overflow:hidden">{esc(spec["tip"])}</div></div>''' if spec.get("tip") else '<div style="border-top:2px solid #EADBCB"></div>'
    page = f'''<div style="display:flex;padding:30px;background-color:#FFF8F0;font-family:{FONTS};line-height:1.3">
      <div style="flex:1;display:flex;flex-direction:column;background-color:#FFFFFF;border:3px solid #F2D9C0;
        border-radius:36px;overflow:hidden">
        <div style="display:flex;align-items:center;height:120px;padding:0 40px;background-color:#FF8A4C;
          font-size:44px;color:#FFFFFF">{esc(spec["meal"])} · 约 {esc(spec["kcal"])} 千卡</div>
        <div style="display:flex;flex-direction:column;gap:24px;padding:40px 40px 34px">
          <div style="display:flex;gap:16px">{cells}</div>
          {tip}
          <div style="font-size:22px;color:#AAAAAA">{esc(spec.get("note") or "估算值")}</div></div></div></div>'''
    render_html(page, out, W)
    print(out)


if __name__ == "__main__":
    main()
