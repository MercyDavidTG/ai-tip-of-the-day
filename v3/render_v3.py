"""Insights of the Day v3 - the email, design 5: Mercy's reference look, built for classic Outlook.

Classic Outlook draws mail with Word's engine, which ignores percentage widths, "height:auto" on images, padding
on <div> and most modern CSS. So every image carries an exact width and height, every column an exact pixel
width, every block of text sits in its own table cell, and line heights are fixed in pixels. Check a change with
Word (scratch script word_render.ps1) before sending it to people.

Layout (600 px): dark masthead -> header image -> cream card (topic pill, serif headline, plain-English line,
THE QUICK FIX | KEY TAKEAWAYS, yesterday's answer, riddle panel) -> footer row -> small links.
Images come from v3/make_assets.py (docs/v3/assets). Plain hyphens only, no emojis.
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
DESIGN = "v3-design-5"  # change this when the design changes; the next run re-renders the open mail
BRAND = os.getenv("V3_BRAND", "Team Insights")

NIGHT, CREAM, PAPER, PANEL = "#0D1411", "#FBF6EE", "#F0EBE2", "#101815"
INK, BODY, TEXT, MUTED, GOLD, GOLD_DARK, LINE = "#16130F", "#55504A", "#2A2621", "#8A8276", "#C89A54", "#9C7434", "#E2D8C8"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "'Segoe UI',Arial,sans-serif"
MONO = "Consolas,'Courier New',monospace"
LANES = {  # pill label and icon, by the story's lane
    "data": ("DATA ENGINEERING", "database"), "agents": ("AI AGENTS", "spark"), "frontier": ("FRONTIER AI", "spark"),
    "open": ("OPEN MODELS", "code"), "creative": ("CREATIVE AI", "spark"), "science": ("AI FOR SCIENCE", "trend"),
    "plans": ("AI TOOLS", "spark"), "aws": ("CLOUD", "cloud"), "docker": ("DEV TOOLS", "code"),
}
TAKEAWAY_ICONS = ["layers", "bars", "bolt"]

# fixed geometry (px)
W, PAD = 600, 32
INNER = W - 2 * PAD            # 536
LEFT, GUT, RIGHT = 262, 24, 536 - 262 - 2 * 24 - 1   # 225; plus a 1 px divider


def esc(t) -> str:
    return html.escape(str(t or ""), quote=True)


def plain(t: str) -> str:
    return re.sub(r"`([^`]+)`", r"\1", t or "")


def rich(t: str, size: int) -> str:
    out = html.escape(t or "", quote=False)
    return re.sub(r"`([^`]+)`", lambda m: (
        f'<span style="font-family:{MONO};font-size:{size - 1}px;background-color:#F1E6D4;color:{INK};">'
        f'&nbsp;{m.group(1)}&nbsp;</span>'), out)


def img(name: str, w: int, h: int, alt: str = "", extra: str = "") -> str:
    return (f'<img src="{ASSETS}{name}" width="{w}" height="{h}" alt="{esc(alt)}" border="0" '
            f'style="display:block;width:{w}px;height:{h}px;border:0;outline:none;text-decoration:none;{extra}">')


def tbl(inner: str, width: int | str = "100%", extra: str = "") -> str:
    return (f'<table role="presentation" width="{width}" cellpadding="0" cellspacing="0" border="0" '
            f'style="border-collapse:collapse;mso-table-lspace:0pt;mso-table-rspace:0pt;{extra}">{inner}</table>')


def spacer(h: int) -> str:
    return f'<tr><td height="{h}" style="height:{h}px;font-size:0;line-height:0;mso-line-height-rule:exactly;">&nbsp;</td></tr>'


def heading(label: str, width: int, line: int) -> str:
    """'THE QUICK FIX ------' with a gold line to the right."""
    return tbl(
        "<tr>"
        f'<td width="{width - line}" valign="middle" style="font-family:{SERIF};font-size:13px;line-height:18px;'
        f'mso-line-height-rule:exactly;letter-spacing:3px;font-weight:bold;color:{INK};">{label}</td>'
        f'<td width="{line}" valign="middle">' + tbl(
            f'<tr><td height="1" bgcolor="{GOLD}" style="height:1px;background-color:{GOLD};font-size:0;line-height:0;">'
            f'&nbsp;</td></tr>', line) + "</td></tr>", width)


def render(card: dict, reveal: dict | None) -> tuple[str, str]:
    day = dt.date.fromisoformat(card["date"])
    subject = f"{plain(card['subject'])} | Insights #{card['no']}"
    web = f"{SITE}archive/{day}.html"
    pill, pill_icon = LANES.get(card.get("lane", ""), ("AI + TECH", "spark"))
    rid = card.get("riddle") or RIDDLES[card.get("riddle_index", 0) % len(RIDDLES)]
    nxt = "Monday's" if day.weekday() == 4 else "tomorrow's"
    src_name, src_url = card["sources"][0]
    steps = (card.get("steps") or [])[:3]
    takeaways = (card.get("takeaways") or [])[:3]
    share = "mailto:?" + urllib.parse.urlencode(
        {"subject": f"Worth 30 seconds: {plain(card['subject'])}",
         "body": f"From today's Insight of the Day:\n\n{plain(card['subject'])}\n{card.get('context', '')}\n\n{web}"},
        quote_via=urllib.parse.quote)
    filler = "&#847;&zwnj;&nbsp;" * 60
    date_txt = f"{day:%a}, {day.day} {day:%b %Y}"

    # THE QUICK FIX rows: badge 40 | gap 12 | text
    step_rows = "".join(
        f'<tr><td width="40" valign="top" style="padding:0 0 14px 0;">{img(f"n{i}.png", 40, 40, f"{i:02d}")}</td>'
        f'<td width="{LEFT - 40}" valign="middle" style="padding:0 0 14px 14px;font-family:{SANS};font-size:14.5px;'
        f'line-height:21px;mso-line-height-rule:exactly;color:{TEXT};">{rich(s, 14)}</td></tr>'
        for i, s in enumerate(steps, 1))
    # KEY TAKEAWAYS rows: icon 28 | gap 14 | text
    take_rows = "".join(
        f'<tr><td width="28" valign="top" style="padding:2px 0 18px 0;">{img(f"i-{TAKEAWAY_ICONS[i]}.png", 28, 28)}</td>'
        f'<td width="{RIGHT - 28}" valign="middle" style="padding:0 0 18px 14px;font-family:{SANS};font-size:14.5px;'
        f'line-height:21px;mso-line-height-rule:exactly;color:{TEXT};">{esc(s)}</td></tr>'
        for i, s in enumerate(takeaways))

    columns = tbl(
        "<tr>"
        f'<td width="{LEFT}" valign="top">' + heading("THE QUICK FIX", LEFT, 70)
        + tbl(f'<tr><td height="16" style="font-size:0;line-height:0;">&nbsp;</td></tr>', LEFT)
        + tbl(step_rows, LEFT) + "</td>"
        f'<td width="{GUT}" style="font-size:0;">&nbsp;</td>'
        f'<td width="1" bgcolor="#D6CCBB" style="width:1px;background-color:#D6CCBB;font-size:0;">&nbsp;</td>'
        f'<td width="{GUT}" style="font-size:0;">&nbsp;</td>'
        f'<td width="{RIGHT}" valign="top">' + heading("KEY TAKEAWAYS", RIGHT, 34)
        + tbl(f'<tr><td height="16" style="font-size:0;line-height:0;">&nbsp;</td></tr>', RIGHT)
        + tbl(take_rows, RIGHT) + "</td></tr>", INNER)

    yesterday = ""
    if reveal:
        yesterday = (spacer(6) + f'<tr><td style="font-family:{SERIF};font-size:13.5px;line-height:20px;mso-line-height-rule:exactly;'
                     f'font-style:italic;color:{MUTED};">{esc(reveal["label"]).capitalize()}: <b style="font-style:normal;'
                     f'color:{GOLD_DARK};">{esc(reveal["a"])}</b>. {esc(reveal["why"])}</td></tr>' + spacer(18))
    else:
        yesterday = spacer(14)

    # riddle panel: 18 | qmark 88 | 18 | line 1 | 22 | text | 22
    RTEXT = INNER - 18 - 88 - 18 - 1 - 22 - 22
    riddle = tbl(
        "<tr>"
        f'<td width="18" bgcolor="{PANEL}" style="background-color:{PANEL};font-size:0;">&nbsp;</td>'
        f'<td width="88" bgcolor="{PANEL}" valign="middle" style="background-color:{PANEL};padding:16px 0;">{img("qmark.png", 88, 88, "?")}</td>'
        f'<td width="18" bgcolor="{PANEL}" style="background-color:{PANEL};font-size:0;">&nbsp;</td>'
        f'<td width="1" bgcolor="{PANEL}" valign="middle" style="background-color:{PANEL};">'
        + tbl(f'<tr><td width="1" height="70" bgcolor="#3A433F" style="width:1px;height:70px;background-color:#3A433F;'
              f'font-size:0;line-height:0;">&nbsp;</td></tr>', 1) + "</td>"
        f'<td width="22" bgcolor="{PANEL}" style="background-color:{PANEL};font-size:0;">&nbsp;</td>'
        f'<td width="{RTEXT}" bgcolor="{PANEL}" valign="middle" style="background-color:{PANEL};padding:18px 0;">'
        + tbl(
            f'<tr><td style="font-family:{SANS};font-size:11px;line-height:14px;mso-line-height-rule:exactly;letter-spacing:4px;'
            f'font-weight:bold;color:#EDE6D8;">RIDDLE <span style="color:{GOLD};">OF THE DAY</span></td></tr>'
            f'<tr><td height="8" style="font-size:0;line-height:0;">&nbsp;</td></tr>'
            f'<tr><td style="font-family:{SERIF};font-size:17px;line-height:25px;mso-line-height-rule:exactly;font-style:italic;'
            f'color:#EDE6D8;">{esc(rid["q"])}</td></tr>'
            f'<tr><td height="10" style="font-size:0;line-height:0;">&nbsp;</td></tr>'
            f'<tr><td style="font-family:{SANS};font-size:12.5px;line-height:18px;mso-line-height-rule:exactly;color:#C9B48C;">'
            f'No reply needed. Sleep on it: the answer opens {nxt} mail at 10:00 IST.</td></tr>', RTEXT)
        + "</td>"
        f'<td width="22" bgcolor="{PANEL}" style="background-color:{PANEL};font-size:0;">&nbsp;</td>'
        "</tr>", INNER, f"background-color:{PANEL};border-radius:14px;")

    def foot(icon: str, inner: str, width: int, align: str) -> str:
        return (f'<td width="{width}" valign="middle" align="{align}">' + tbl(
            f'<tr><td width="20" valign="middle">{img(f"i-{icon}.png", 20, 20)}</td>'
            f'<td valign="middle" style="padding-left:9px;font-family:{SERIF};font-size:13px;line-height:18px;'
            f'mso-line-height-rule:exactly;color:#3A342C;white-space:nowrap;">{inner}</td></tr>', "auto") + "</td>")

    footer = tbl(
        "<tr>"
        + foot("calendar", date_txt, 168, "left")
        + foot("link", f'Source: <a href="{esc(src_url)}" style="color:{GOLD_DARK};text-decoration:underline;">'
                       f'{esc(src_name)}</a>', 214, "center")
        + foot("clock", "Read time: 30 seconds", 154, "right")
        + "</tr>", INNER)

    pill_tbl = tbl(
        f'<tr><td bgcolor="#F3E6D1" style="background-color:#F3E6D1;border:1px solid #DCC198;border-radius:20px;padding:6px 16px 6px 12px;">'
        + tbl(f'<tr><td width="16" valign="middle">{img(f"i-{pill_icon}.png", 16, 16)}</td>'
              f'<td valign="middle" style="padding-left:9px;font-family:{SANS};font-size:11px;line-height:14px;'
              f'mso-line-height-rule:exactly;letter-spacing:3px;font-weight:bold;color:#3A2E1E;white-space:nowrap;">{pill}</td></tr>',
              "auto")
        + "</td></tr>", "auto")

    masthead = tbl(
        "<tr>"
        f'<td width="18" valign="middle">{img("i-logo.png", 18, 18)}</td>'
        f'<td width="140" valign="middle" style="padding-left:9px;font-family:{SERIF};font-size:18px;line-height:22px;'
        f'mso-line-height-rule:exactly;color:#F2EEE6;white-space:nowrap;">{esc(BRAND)}</td>'
        f'<td width="190" valign="middle">' + tbl(
            f'<tr><td height="1" bgcolor="#3F4743" style="height:1px;background-color:#3F4743;font-size:0;line-height:0;">'
            f'&nbsp;</td></tr>', 190) + "</td>"
        f'<td width="188" align="right" valign="middle" style="font-family:{SERIF};font-size:14px;line-height:20px;'
        f'mso-line-height-rule:exactly;color:#E6E0D4;white-space:nowrap;">{date_txt} &nbsp;|&nbsp; #{card["no"]:03d}</td>'
        "</tr>", INNER)

    body = f"""<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="x-apple-disable-message-reformatting"><meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>{esc(subject)}</title>
<!--[if mso]><xml><o:OfficeDocumentSettings><o:AllowPNG/><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml><![endif]-->
<style>
table,td{{border-collapse:collapse;mso-table-lspace:0pt;mso-table-rspace:0pt;}}
img{{-ms-interpolation-mode:bicubic;}}
a{{text-decoration:underline;}}
</style></head>
<body style="margin:0;padding:0;background-color:{PAPER};" bgcolor="{PAPER}">
<!-- {DESIGN} -->
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:{PAPER};">{esc(card.get('preheader'))}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAPER}" style="background-color:{PAPER};border-collapse:collapse;"><tr><td align="center" style="padding:20px 0 28px 0;">
<table role="presentation" width="{W}" cellpadding="0" cellspacing="0" border="0" style="width:{W}px;border-collapse:collapse;mso-table-lspace:0pt;mso-table-rspace:0pt;">

<tr><td width="{W}" bgcolor="{NIGHT}" style="background-color:{NIGHT};border-radius:16px 16px 0 0;padding:22px {PAD}px 6px {PAD}px;">{masthead}</td></tr>
<tr><td width="{W}" bgcolor="{CREAM}" style="background-color:{CREAM};font-size:0;line-height:0;">{img("hero.jpg", W, 320, "Insight of the Day", f"color:#F2EEE6;font-family:{SERIF};font-size:28px;")}</td></tr>

<tr><td width="{W}" bgcolor="{CREAM}" style="background-color:{CREAM};border-radius:0 0 16px 16px;padding:2px {PAD}px 24px {PAD}px;">
{tbl(
    f'<tr><td>{pill_tbl}</td></tr>' + spacer(16)
    + f'<tr><td style="font-family:{SERIF};font-size:32px;line-height:38px;mso-line-height-rule:exactly;font-weight:bold;'
      f'letter-spacing:-0.5px;color:{INK};">{esc(plain(card["subject"]))}</td></tr>' + spacer(10)
    + f'<tr><td style="font-family:{SANS};font-size:16px;line-height:24px;mso-line-height-rule:exactly;color:{BODY};">'
      f'{esc(card.get("context"))}</td></tr>' + spacer(28)
    + f'<tr><td>{columns}</td></tr>'
    + yesterday
    + f'<tr><td>{riddle}</td></tr>' + spacer(22)
    + f'<tr><td height="1" bgcolor="{LINE}" style="height:1px;background-color:{LINE};font-size:0;line-height:0;">&nbsp;</td></tr>'
    + spacer(16) + f'<tr><td>{footer}</td></tr>', INNER)}
</td></tr>

<tr><td align="center" style="padding:16px 8px 0 8px;font-family:{SANS};font-size:12px;line-height:20px;mso-line-height-rule:exactly;color:{MUTED};">
<a href="{esc(share)}" style="color:#3A342C;">Forward to a colleague</a> &nbsp;/&nbsp; <a href="{SITE}" style="color:{MUTED};">All past insights</a> &nbsp;/&nbsp; <a href="{web}" style="color:{MUTED};">Open in browser</a><br>
<span style="font-size:11px;">{MARK}, checked before sending.</span></td></tr>

</table></td></tr></table>
</body></html>
"""
    return subject, body
