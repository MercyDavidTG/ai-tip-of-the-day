"""Insights of the Day v3 - the email, design 4 (Mercy's reference, 30 Nov 2026).

Dark masthead (Team Insights, date, issue) -> cinematic header image (Insight of the Day) -> cream card: topic
pill, serif headline, one plain-English line -> THE QUICK FIX (3 gold numbered steps) | KEY TAKEAWAYS (3 gold
icons) -> yesterday's answer -> dark riddle panel with a glass question mark -> footer (date, source, read time).

Images (header, question mark, badges, icons) are drawn by v3/make_assets.py and served from GitHub Pages
(docs/v3/assets). Everything else is live text, so the mail still reads well if pictures are blocked.
Built for Outlook: tables, inline styles, bgcolor on coloured cells; rounded corners show where supported.
Plain hyphens only, no emojis.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
RIDDLES = json.loads((HERE / "riddles.json").read_text(encoding="utf-8"))["riddles"]
SITE = "https://mercydavidtg.github.io/ai-tip-of-the-day/v3/"
ASSETS = SITE + "assets/"
MARK = "Curated from trusted public sources"
DESIGN = "v3-design-4"  # change this when the design changes; the next run re-renders the open mail
BRAND = os.getenv("V3_BRAND", "Team Insights")
REPLY_TO = os.getenv("V3_REPLY_TO", "")  # where "Think & Reply" answers go; empty = link to the web page

NIGHT, CREAM, PAPER, PANEL = "#0D1411", "#FBF6EE", "#F0EBE2", "#101815"
INK, BODY, MUTED, GOLD, GOLD_DARK, LINE = "#16130F", "#55504A", "#8A8276", "#C89A54", "#9C7434", "#E2D8C8"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "Consolas,'Courier New',monospace"
LANES = {  # pill label and icon, by the story's lane
    "data": ("DATA ENGINEERING", "database"), "agents": ("AI AGENTS", "spark"), "frontier": ("FRONTIER AI", "spark"),
    "open": ("OPEN MODELS", "code"), "creative": ("CREATIVE AI", "spark"), "science": ("AI FOR SCIENCE", "trend"),
    "plans": ("AI TOOLS", "spark"), "aws": ("CLOUD", "cloud"), "docker": ("DEV TOOLS", "code"),
}
TAKEAWAY_ICONS = ["layers", "bars", "bolt"]


def esc(t) -> str:
    return html.escape(str(t or ""), quote=True)


def plain(t: str) -> str:
    return re.sub(r"`([^`]+)`", r"\1", t or "")


def rich(t: str, size: int) -> str:
    out = html.escape(t or "", quote=False)
    return re.sub(r"`([^`]+)`", lambda m: (
        f'<span style="font-family:{MONO};font-size:{size - 1}px;background:#F1E6D4;color:{INK};padding:1px 6px;'
        f'border-radius:4px;">{m.group(1)}</span>'), out)


def img(name: str, w: int, alt: str = "", style: str = "") -> str:
    return (f'<img src="{ASSETS}{name}" width="{w}" alt="{esc(alt)}" border="0" '
            f'style="display:block;width:{w}px;max-width:{w}px;height:auto;border:0;outline:none;{style}">')


def heading(text: str) -> str:
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td nowrap style="font-family:{SERIF};font-size:13px;letter-spacing:4px;font-weight:bold;color:{INK};'
            f'padding-right:14px;">{text}</td>'
            f'<td width="100%" valign="middle"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            f'border="0"><tr><td height="1" bgcolor="{GOLD}" style="background:{GOLD};font-size:0;line-height:0;">&nbsp;'
            f'</td></tr></table></td></tr></table>')


def render(card: dict, reveal: dict | None) -> tuple[str, str]:
    day = dt.date.fromisoformat(card["date"])
    subject = f"{plain(card['subject'])} | Insights #{card['no']}"
    web = f"{SITE}archive/{day}.html"
    pill, pill_icon = LANES.get(card.get("lane", ""), ("AI + TECH", "spark"))
    rid = RIDDLES[card["riddle_index"]]
    src_name, src_url = card["sources"][0]
    steps = (card.get("steps") or [])[:3]
    takeaways = (card.get("takeaways") or [])[:3]
    share = "mailto:?" + urllib.parse.urlencode(
        {"subject": f"Worth 30 seconds: {plain(card['subject'])}",
         "body": f"From today's Insight of the Day:\n\n{plain(card['subject'])}\n{card.get('context', '')}\n\n{web}"},
        quote_via=urllib.parse.quote)
    reply = (f"mailto:{REPLY_TO}?" + urllib.parse.urlencode({"subject": f"Riddle answer, Insights #{card['no']}"},
                                                           quote_via=urllib.parse.quote)) if REPLY_TO else web
    filler = "&#847;&zwnj;&nbsp;" * 60

    step_rows = "".join(
        f'<tr><td width="44" valign="middle" style="padding:8px 0;">{img(f"n{i}.png", 40, f"{i:02d}")}</td>'
        f'<td valign="middle" style="padding:8px 0 8px 14px;font-family:{SANS};font-size:15px;line-height:1.45;color:#2A2621;">'
        f'{rich(s, 14)}</td></tr>' for i, s in enumerate(steps, 1))
    take_rows = "".join(
        f'<tr><td width="34" valign="middle" style="padding:10px 0;">{img(f"i-{TAKEAWAY_ICONS[i]}.png", 28)}</td>'
        f'<td valign="middle" style="padding:10px 0 10px 14px;font-family:{SANS};font-size:15px;line-height:1.45;color:#2A2621;">'
        f'{esc(s)}</td></tr>' for i, s in enumerate(takeaways))

    yesterday = ""
    if reveal:
        yesterday = (f'<tr><td style="padding:22px 0 0;font-family:{SERIF};font-size:14px;line-height:1.55;font-style:italic;'
                     f'color:{MUTED};">{esc(reveal["label"]).capitalize()}: <b style="font-style:normal;color:{GOLD_DARK};">'
                     f'{esc(reveal["a"])}</b>. {esc(reveal["why"])}</td></tr>')

    body = f"""<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>{esc(subject)}</title>
<style>
@media only screen and (max-width:620px){{
 .wrap{{width:100% !important;}} .pad{{padding-left:20px !important;padding-right:20px !important;}}
 .stack{{display:block !important;width:100% !important;}} .hide{{display:none !important;}}
 .h1{{font-size:28px !important;}} .gapc{{height:18px !important;}}
}}
</style></head>
<body style="margin:0;padding:0;background:{PAPER};" bgcolor="{PAPER}">
<!-- {DESIGN} -->
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:{PAPER};">{esc(card.get('preheader'))}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAPER}" style="background:{PAPER};"><tr><td align="center" style="padding:20px 8px 28px;">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;">

<tr><td bgcolor="{NIGHT}" class="pad" style="background:{NIGHT};border-radius:18px 18px 0 0;padding:22px 32px 4px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="22" valign="middle">{img("i-logo.png", 18, "")}</td>
<td nowrap valign="middle" style="padding-left:8px;font-family:{SERIF};font-size:18px;color:#F2EEE6;">{esc(BRAND)}</td>
<td width="100%" valign="middle" class="hide" style="padding:0 16px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td height="1" bgcolor="#3F4743" style="background:#3F4743;font-size:0;line-height:0;">&nbsp;</td></tr></table></td>
<td nowrap align="right" valign="middle" style="font-family:{SERIF};font-size:14px;color:#E6E0D4;">{day:%a}, {day.day} {day:%b %Y} &nbsp;|&nbsp; #{card['no']:03d}</td>
</tr></table></td></tr>

<tr><td bgcolor="{NIGHT}" style="background:{NIGHT};font-size:0;line-height:0;">{img("hero.jpg", 600, "Insight of the Day", f"width:100%;max-width:600px;color:#F2EEE6;font-family:{SERIF};font-size:30px;")}</td></tr>

<tr><td bgcolor="{CREAM}" class="pad" style="background:{CREAM};border-radius:0 0 18px 18px;padding:0 32px 26px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">

<tr><td><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td bgcolor="#F3E6D1" style="background:#F3E6D1;border:1px solid #DCC198;border-radius:20px;padding:6px 16px 6px 12px;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td valign="middle">{img(f"i-{pill_icon}.png", 16, "")}</td>
<td valign="middle" style="padding-left:9px;font-family:{SANS};font-size:11px;letter-spacing:3px;font-weight:bold;color:#3A2E1E;">{pill}</td></tr></table>
</td></tr></table></td></tr>

<tr><td class="h1" style="padding:16px 0 0;font-family:{SERIF};font-size:34px;line-height:1.12;font-weight:bold;letter-spacing:-0.6px;color:{INK};">{esc(plain(card['subject']))}</td></tr>
<tr><td style="padding:12px 0 0;font-family:{SANS};font-size:16.5px;line-height:1.5;color:{BODY};">{esc(card.get('context'))}</td></tr>

<tr><td style="padding:28px 0 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td class="stack" width="53%" valign="top">{heading("THE QUICK FIX")}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:8px;">{step_rows}</table></td>
<td class="hide" width="22" style="font-size:0;">&nbsp;</td>
<td class="hide" width="1" bgcolor="#CFC5B5" style="background:#CFC5B5;font-size:0;">&nbsp;</td>
<td class="hide" width="22" style="font-size:0;">&nbsp;</td>
<td class="stack" valign="top"><div class="gapc" style="height:0;font-size:0;line-height:0;">&nbsp;</div>{heading("KEY TAKEAWAYS")}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:8px;">{take_rows}</table></td>
</tr></table></td></tr>
{yesterday}

<tr><td style="padding:22px 0 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td bgcolor="{PANEL}" style="background:{PANEL};border-radius:16px;padding:14px 20px 14px 10px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td class="hide" width="96" valign="middle">{img("qmark.png", 92, "?")}</td>
<td class="hide" width="1" valign="middle" style="padding:0 0 0 6px;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="1" height="64" bgcolor="#3A433F" style="background:#3A433F;font-size:0;line-height:0;">&nbsp;</td></tr></table></td>
<td valign="middle" style="padding:6px 16px 6px 20px;">
<div style="font-family:{SANS};font-size:11px;letter-spacing:4px;font-weight:bold;color:#EDE6D8;">RIDDLE <span style="color:{GOLD};">OF THE DAY</span></div>
<div style="font-family:{SERIF};font-size:17.5px;line-height:1.45;font-style:italic;color:#EDE6D8;padding-top:8px;">{esc(rid['q'])}</div></td>
<td width="1%" nowrap valign="middle" class="stack" style="padding:6px 0;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td style="border:1px solid {GOLD};border-radius:6px;padding:9px 16px;">
<a href="{esc(reply)}" style="font-family:{SERIF};font-size:14px;color:#E9C98D;text-decoration:none;">Think &amp; Reply &rarr;</a></td></tr></table></td>
</tr></table></td></tr></table></td></tr>

<tr><td style="padding:22px 0 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td height="1" bgcolor="{LINE}" style="background:{LINE};font-size:0;line-height:0;">&nbsp;</td></tr></table></td></tr>
<tr><td style="padding:16px 0 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td class="stack" valign="middle" style="padding:4px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td>{img("i-calendar.png", 20, "")}</td><td style="padding-left:10px;font-family:{SERIF};font-size:13.5px;color:#3A342C;">{day:%a}, {day.day} {day:%b %Y}</td></tr></table></td>
<td class="stack" valign="middle" align="center" style="padding:4px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td>{img("i-link.png", 20, "")}</td><td style="padding-left:10px;font-family:{SERIF};font-size:13.5px;color:#3A342C;">Source: <a href="{esc(src_url)}" style="color:{GOLD_DARK};text-decoration:underline;">{esc(src_name)}</a></td></tr></table></td>
<td class="stack" valign="middle" align="right" style="padding:4px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td>{img("i-clock.png", 20, "")}</td><td style="padding-left:10px;font-family:{SERIF};font-size:13.5px;color:#3A342C;">Read time: 30 seconds</td></tr></table></td>
</tr></table></td></tr>

</table></td></tr>

<tr><td align="center" style="padding:16px 8px 0;font-family:{SANS};font-size:12px;line-height:1.8;color:{MUTED};">
<a href="{esc(share)}" style="color:#3A342C;text-decoration:underline;">Forward to a colleague</a> &nbsp;/&nbsp; <a href="{SITE}" style="color:{MUTED};text-decoration:underline;">All past insights</a> &nbsp;/&nbsp; <a href="{web}" style="color:{MUTED};text-decoration:underline;">Open in browser</a><br>
<span style="font-size:11px;">{MARK}, checked before sending. The riddle's answer opens the next mail.</span></td></tr>

</table></td></tr></table>
</body></html>
"""
    return subject, body
