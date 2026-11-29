"""Insights of the Day v3 - the email, magazine style.

Masthead -> topic ticker -> big headline -> yesterday's answer -> 01 THE TREND -> 02 THE TIP + IN PLAIN ENGLISH
-> 03 DO IT NOW (step cards) -> big number + THINK ABOUT IT pull quote -> source button -> riddle mystery box
-> your week. The accent colour follows the day's topic, so every day looks different.

Built for Outlook (desktop, web, mobile): tables, inline styles, bgcolor on every coloured cell, no images,
no web fonts, no scripts. A small <style> block only adds phone stacking where the mail app supports it.
Plain hyphens only, no emojis.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
RIDDLES = json.loads((HERE / "riddles.json").read_text(encoding="utf-8"))["riddles"]
SITE = "https://mercydavidtg.github.io/ai-tip-of-the-day/v3/"
MARK = "Curated from trusted public sources"
DESIGN = "v3-design-2"  # change this when the design changes; the next run re-renders the open mail

NIGHT, PAPER, WHITE, INK = "#0B0B12", "#F3F0EA", "#FFFFFF", "#15151F"
SUN, MUTED, LINE = "#FFD23F", "#6B6760", "#E2DDD3"
MYSTERY, MYSTERY2 = "#1C1233", "#2B1D4D"
FONT = "'Segoe UI',Arial,Helvetica,sans-serif"
MONO = "Consolas,'Courier New',monospace"
# topic -> (name, accent, light tint, deep shade)
TOPICS = {
    "ai": ("AI", "#4F46E5", "#EEF0FF", "#312E81"),
    "prompting": ("PROMPTING", "#7C3AED", "#F3EDFF", "#4C1D95"),
    "ml": ("MACHINE LEARNING", "#0F766E", "#E6F6F3", "#134E4A"),
    "stats": ("STATISTICS", "#C2410C", "#FFF1E8", "#7C2D12"),
    "data": ("DATA", "#0369A1", "#E6F3FB", "#0C4A6E"),
    "python": ("PYTHON", "#15803D", "#E8F7ED", "#14532D"),
    "dev": ("DEVELOPER TOOLS", "#BE185D", "#FDEBF3", "#831843"),
    "cloud": ("CLOUD", "#0E7490", "#E5F6FA", "#164E63"),
    "security": ("SECURITY", "#B91C1C", "#FDECEC", "#7F1D1D"),
}
TRUST = {"official": "Official source", "mixed": "Official + press", "reported": "Reported by 2+ outlets"}


def esc(t) -> str:
    return html.escape(str(t or ""), quote=True)


def plain(t: str) -> str:
    return re.sub(r"`([^`]+)`", r"\1", t or "")


def rich(t: str, size: int) -> str:
    out = html.escape(t or "", quote=False)
    return re.sub(r"`([^`]+)`", lambda m: (
        f'<span style="font-family:{MONO};font-size:{size - 1}px;background:#F1EEE7;color:{INK};padding:0 4px;'
        f'border:1px solid #DED8CC;">{m.group(1)}</span>'), out)


def kicker(text: str, color: str) -> str:
    return (f'<div style="font-family:{MONO};font-size:11px;letter-spacing:3px;font-weight:bold;color:{color};'
            f'text-transform:uppercase;padding-bottom:4px;">{text}</div>')


def section(num: str, title: str, accent: str, inner: str, bg: str = WHITE) -> str:
    """A numbered magazine section: big number on the left, content on the right."""
    return (f'<tr><td bgcolor="{bg}" style="background:{bg};padding:18px 24px 6px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td width="58" valign="top" class="num" style="font-family:{FONT};font-size:34px;line-height:1;font-weight:900;'
            f'color:{accent};padding-right:10px;">{num}</td>'
            f'<td valign="top">{kicker(title, accent)}{inner}</td></tr></table></td></tr>')


def render(card: dict, reveal: dict | None) -> tuple[str, str]:
    day = dt.date.fromisoformat(card["date"])
    subject = f"{plain(card['subject'])} | Insights #{card['no']}"
    web = f"{SITE}archive/{day}.html"
    evergreen = card.get("kind") == "evergreen"
    tname, accent, tint, deep = TOPICS.get(card.get("topic", ""), TOPICS["ai"])
    rid = RIDDLES[card["riddle_index"]]
    nxt = "Monday" if day.weekday() == 4 else "tomorrow"
    src_name, src_url = card["sources"][0]
    share = "mailto:?" + urllib.parse.urlencode(
        {"subject": f"Worth 30 seconds: {plain(card['subject'])}",
         "body": f"From today's Insights of the Day:\n\n{plain(card['tip'])}\n\n{web}"}, quote_via=urllib.parse.quote)
    filler = "&#847;&zwnj;&nbsp;" * 60
    ctx_title = "The problem" if evergreen else "The trend"
    angle_title = "Why it matters" if evergreen else "Think about it"
    ticker = " &nbsp;/&nbsp; ".join([f"TOPIC: {tname}", "30-SECOND READ", "RIDDLE INSIDE"]
                                    + (["CLASSIC TIP"] if evergreen else []))

    # yesterday's answer: a sticky note
    if reveal:
        note = (f'{kicker(esc(reveal["label"]) + " - SOLVED", INK)}'
                f'<div style="font-family:{FONT};font-size:13px;line-height:1.45;color:#3A3527;"><i>{esc(reveal["q"])}</i></div>'
                f'<div style="font-family:{FONT};font-size:15px;line-height:1.4;font-weight:bold;color:{INK};padding-top:4px;">'
                f'{esc(reveal["a"])}</div>'
                f'<div style="font-family:{FONT};font-size:12.5px;line-height:1.4;color:#3A3527;padding-top:2px;">{esc(reveal["why"])}</div>')
    else:
        note = (f'{kicker("New here?", INK)}<div style="font-family:{FONT};font-size:13.5px;line-height:1.45;color:{INK};">'
                "Every mail ends with a riddle. The answer opens the next mail, so keep reading to the end.</div>")

    # step cards side by side
    steps = card["steps"]
    w = int(100 / len(steps))
    cells = []
    for i, s in enumerate(steps, 1):
        cells.append(
            f'<td class="stack" width="{w}%" valign="top" style="padding:0 {4 if i < len(steps) else 0}px 0 {4 if i > 1 else 0}px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td bgcolor="{tint}" style="background:{tint};border-top:4px solid {accent};padding:10px 11px 12px;">'
            f'<div style="font-family:{FONT};font-size:22px;line-height:1;font-weight:900;color:{accent};">{i}</div>'
            f'<div style="font-family:{FONT};font-size:13.5px;line-height:1.4;color:{INK};padding-top:6px;">{rich(s, 13)}</div>'
            f'</td></tr></table></td>')
    step_html = ('<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                 + "".join(cells) + "</tr></table>")

    num_cell = ""
    if card.get("number"):
        v, lab = card["number"]
        num_cell = (f'<td class="stack" width="34%" valign="middle" bgcolor="{accent}" style="background:{accent};padding:14px 14px;">'
                    f'<div style="font-family:{FONT};font-size:30px;line-height:1.05;font-weight:900;color:#FFFFFF;">{esc(v)}</div>'
                    f'<div style="font-family:{FONT};font-size:12px;line-height:1.3;color:#FFFFFF;padding-top:4px;">{esc(lab)}</div></td>'
                    '<td class="hide" width="14" style="font-size:0;">&nbsp;</td>')
    quote = (f'<td class="stack" valign="middle" style="border-left:5px solid {accent};padding:4px 0 4px 14px;">'
             f'{kicker(angle_title, accent)}'
             f'<div style="font-family:Georgia,\'Times New Roman\',serif;font-size:18px;line-height:1.4;font-style:italic;color:{INK};">'
             f'{rich(card["angle"], 16)}</div></td>')

    week = []
    for i, n in enumerate(["MON", "TUE", "WED", "THU", "FRI"]):
        if i < day.weekday():
            bg, fg, bd = accent, "#FFFFFF", accent
        elif i == day.weekday():
            bg, fg, bd = SUN, INK, INK
        else:
            bg, fg, bd = WHITE, "#A8A296", "#D9D3C7"
        week.append(f'<td width="19%" align="center" bgcolor="{bg}" style="background:{bg};border:2px solid {bd};padding:6px 0;'
                    f'font-family:{FONT};font-size:10.5px;font-weight:bold;letter-spacing:1px;color:{fg};">{n}</td>'
                    + ('<td width="1%" style="font-size:0;">&nbsp;</td>' if i < 4 else ""))

    body = f"""<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting">
<meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only">
<title>{esc(subject)}</title>
<style>
@media only screen and (max-width:620px){{
  .wrap{{width:100% !important;}}
  .stack{{display:block !important;width:100% !important;padding:0 0 8px 0 !important;}}
  .hide{{display:none !important;}}
  .num{{font-size:26px !important;width:40px !important;}}
  .h1{{font-size:25px !important;}}
}}
</style></head>
<body style="margin:0;padding:0;background:{PAPER};" bgcolor="{PAPER}">
<!-- {DESIGN} -->
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:{PAPER};">{esc(card.get('preheader'))}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAPER}" style="background:{PAPER};"><tr><td align="center" style="padding:16px 8px 24px;">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;">

<!-- masthead -->
<tr><td bgcolor="{NIGHT}" style="background:{NIGHT};padding:16px 24px 14px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td valign="bottom"><div style="font-family:{FONT};font-size:26px;line-height:1;font-weight:900;letter-spacing:4px;color:#FFFFFF;">INSIGHTS</div>
<div style="font-family:{MONO};font-size:11px;letter-spacing:6px;font-weight:bold;color:{SUN};padding-top:5px;">OF THE DAY</div></td>
<td align="right" valign="bottom"><div style="font-family:{FONT};font-size:30px;line-height:1;font-weight:900;color:{SUN};">#{card['no']}</div>
<div style="font-family:{MONO};font-size:11px;letter-spacing:2px;color:#B9B4AA;padding-top:5px;">{day:%a %d %b %Y}</div></td>
</tr></table></td></tr>

<!-- ticker -->
<tr><td bgcolor="{accent}" style="background:{accent};padding:7px 24px;font-family:{MONO};font-size:11px;letter-spacing:2px;font-weight:bold;color:#FFFFFF;">{ticker}</td></tr>

<!-- headline -->
<tr><td bgcolor="{NIGHT}" style="background:{NIGHT};padding:22px 24px 24px;">
{kicker("Today's big idea", SUN)}
<div class="h1" style="font-family:{FONT};font-size:31px;line-height:1.15;font-weight:900;color:#FFFFFF;padding-top:4px;">{esc(plain(card['subject']))}</div>
<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:14px;"><tr><td width="70" height="6" bgcolor="{SUN}" style="background:{SUN};font-size:0;line-height:0;">&nbsp;</td><td width="30" height="6" bgcolor="{accent}" style="background:{accent};font-size:0;line-height:0;">&nbsp;</td></tr></table>
<div style="font-family:{FONT};font-size:15px;line-height:1.5;color:#CFCAC0;padding-top:12px;">{esc(card.get('preheader'))}</div>
</td></tr>

<!-- yesterday's answer -->
<tr><td bgcolor="{PAPER}" style="background:{PAPER};padding:16px 24px 4px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td bgcolor="#FFF3B8" style="background:#FFF3B8;border-left:6px solid {SUN};padding:11px 14px;">{note}</td></tr></table></td></tr>

<!-- body -->
<tr><td bgcolor="{WHITE}" style="background:{WHITE};padding:0;border-top:12px solid {PAPER};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{section("01", ctx_title, accent, f'<div style="font-family:{FONT};font-size:15px;line-height:1.5;color:{INK};">{rich(card["context"], 14)}</div>')}
{section("02", "The tip", accent,
         f'<div style="font-family:{FONT};font-size:18px;line-height:1.35;font-weight:bold;color:{INK};">{rich(card["tip"], 17)}</div>'
         f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px;"><tr>'
         f'<td bgcolor="{tint}" style="background:{tint};padding:11px 14px;border:1px solid {LINE};">'
         f'{kicker("In plain English", deep)}'
         f'<div style="font-family:{FONT};font-size:14.5px;line-height:1.5;color:{INK};">{rich(card.get("plain", ""), 14)}</div>'
         f'</td></tr></table>')}
{section("03", "Do it now", accent, step_html)}
<tr><td bgcolor="{WHITE}" style="background:{WHITE};padding:18px 24px 8px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>{num_cell}{quote}</tr></table></td></tr>
<tr><td bgcolor="{WHITE}" style="background:{WHITE};padding:14px 24px 22px;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td bgcolor="{INK}" style="background:{INK};padding:10px 16px;"><a href="{esc(src_url)}" style="font-family:{FONT};font-size:13.5px;font-weight:bold;color:#FFFFFF;text-decoration:none;">Read the source &rarr;</a></td>
<td style="padding-left:12px;font-family:{FONT};font-size:12px;line-height:1.4;color:{MUTED};">{esc(src_name)}<br>{TRUST.get(card.get('trust'), 'Checked source')}</td>
</tr></table></td></tr>
</table></td></tr>

<!-- riddle mystery box -->
<tr><td bgcolor="{MYSTERY}" style="background:{MYSTERY};padding:20px 24px;border-top:12px solid {PAPER};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="66" valign="top" class="hide" style="font-family:Georgia,serif;font-size:68px;line-height:0.9;font-weight:bold;color:{SUN};">?</td>
<td valign="top">{kicker("Riddle of the day", SUN)}
<div style="font-family:{FONT};font-size:16.5px;line-height:1.4;font-weight:bold;color:#FFFFFF;">{esc(rid['q'])}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:10px;"><tr>
<td width="1%" nowrap style="font-family:{MONO};font-size:10.5px;letter-spacing:1px;color:#BDB2D9;padding-right:8px;">HINT: SELECT THE BAR</td>
<td bgcolor="{MYSTERY2}" style="background:{MYSTERY2};border:1px dashed #7E6BB3;padding:4px 8px;font-family:{FONT};font-size:12.5px;color:{MYSTERY2};">{esc(rid['hint'])}</td></tr></table>
<div style="font-family:{FONT};font-size:12.5px;color:{SUN};padding-top:9px;font-weight:bold;">The answer opens {nxt}'s mail at 10:00 IST. Don't peek, don't tell.</div>
</td></tr></table></td></tr>

<!-- your week -->
<tr><td style="padding:16px 2px 0;">{kicker("Your week", MUTED)}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>{''.join(week)}</tr></table></td></tr>
<tr><td align="center" style="padding:14px 2px 0;font-family:{FONT};font-size:12.5px;line-height:1.7;color:{MUTED};">
<a href="{esc(share)}" style="color:{INK};font-weight:bold;">Forward to a teammate</a> &nbsp;|&nbsp; <a href="{SITE}" style="color:{MUTED};">All past insights</a> &nbsp;|&nbsp; <a href="{web}" style="color:{MUTED};">Open in browser</a><br>
<span style="font-size:11px;color:#9A958B;">{MARK}, checked before sending. One idea a day, under a minute.</span></td></tr>

</table></td></tr></table>
</body></html>
"""
    return subject, body
