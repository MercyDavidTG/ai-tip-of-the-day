"""Insights of the Day v3 - the email, design 3: editorial and minimal.

No boxes and no cards: typography, whitespace and hairlines carry the design, with one accent colour.
About 75 words: one line on the trend, the tip, one plain-English line, one action, one closing question,
and a riddle for tomorrow. Two themes share the same layout: "noir" (muted dark, champagne accent) and
"paper" (warm ivory, oxblood accent).

Built for Outlook (desktop, web, mobile): tables, inline styles, bgcolor on coloured cells, no images, no web
fonts (Georgia and Segoe UI are on every machine), no scripts. Plain hyphens only, no emojis.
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
MARK = "Curated from trusted public sources"
DESIGN = "v3-design-3"  # change this when the design changes; the next run re-renders the open mail
THEME = os.getenv("V3_THEME", "noir")

SANS = "'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"
MONO = "Consolas,'Courier New',monospace"
THEMES = {
    "noir": {"bg": "#131316", "ink": "#F2EFE8", "body": "#ABA79F", "muted": "#7F7C76", "line": "#2D2C31",
             "accent": "#D9B46A", "code": "#24232A", "soft": "#CFCAC1", "scheme": "dark"},
    "paper": {"bg": "#F6F2EA", "ink": "#1B1A17", "body": "#4E4A43", "muted": "#8A857B", "line": "#DCD5C8",
              "accent": "#A3332A", "code": "#EAE3D6", "soft": "#3D3A34", "scheme": "light"},
}
TOPICS = {"ai": "AI", "prompting": "PROMPTING", "ml": "MACHINE LEARNING", "stats": "STATISTICS", "data": "DATA",
          "python": "PYTHON", "dev": "DEVELOPER TOOLS", "cloud": "CLOUD", "security": "SECURITY"}
TRUST = {"official": "official source", "mixed": "official + press", "reported": "reported by 2+ outlets"}


def esc(t) -> str:
    return html.escape(str(t or ""), quote=True)


def plain(t: str) -> str:
    return re.sub(r"`([^`]+)`", r"\1", t or "")


def render(card: dict, reveal: dict | None) -> tuple[str, str]:
    c = THEMES.get(card.get("theme") or THEME, THEMES["noir"])
    day = dt.date.fromisoformat(card["date"])
    subject = f"{plain(card['subject'])} | Insights #{card['no']}"
    web = f"{SITE}archive/{day}.html"
    topic = TOPICS.get(card.get("topic", ""), "AI")
    rid = RIDDLES[card["riddle_index"]]
    nxt = "Monday's" if day.weekday() == 4 else "tomorrow's"
    src_name, src_url = card["sources"][0]
    try_line = card.get("try") or (card.get("steps") or [""])[0]
    share = "mailto:?" + urllib.parse.urlencode(
        {"subject": f"Worth 30 seconds: {plain(card['subject'])}",
         "body": f"From today's Insights of the Day:\n\n{plain(card['tip'])}\n\n{web}"}, quote_via=urllib.parse.quote)
    filler = "&#847;&zwnj;&nbsp;" * 60

    def rich(t: str, size: int) -> str:
        out = html.escape(t or "", quote=False)
        return re.sub(r"`([^`]+)`", lambda m: (
            f'<span style="font-family:{MONO};font-size:{size - 2}px;background:{c["code"]};color:{c["ink"]};'
            f'padding:1px 5px;">{m.group(1)}</span>'), out)

    def label(t: str) -> str:
        return (f'<div style="font-family:{MONO};font-size:10.5px;letter-spacing:3px;font-weight:bold;'
                f'color:{c["accent"]};padding-bottom:8px;">{t}</div>')

    def rule(pad: str = "0") -> str:
        return (f'<tr><td style="padding:{pad};"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
                f'border="0"><tr><td height="1" bgcolor="{c["line"]}" style="background:{c["line"]};font-size:0;'
                f'line-height:0;">&nbsp;</td></tr></table></td></tr>')

    def gap(h: int) -> str:
        return f'<tr><td height="{h}" style="font-size:0;line-height:0;">&nbsp;</td></tr>'

    if reveal:
        yesterday = (f'<tr><td style="padding:14px 0 0;font-family:{SANS};font-size:12.5px;line-height:1.5;color:{c["muted"]};">'
                     f'{esc(reveal["label"]).capitalize()}: <b style="color:{c["accent"]};">{esc(reveal["a"])}</b>. '
                     f'{esc(reveal["why"])}</td></tr>')
    else:
        yesterday = (f'<tr><td style="padding:14px 0 0;font-family:{SANS};font-size:12.5px;line-height:1.5;color:{c["muted"]};">'
                     f'One idea a day, in thirty seconds. Stay to the end: there is a riddle.</td></tr>')

    body = f"""<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting">
<meta name="color-scheme" content="{c['scheme']}"><meta name="supported-color-schemes" content="{c['scheme']}">
<title>{esc(subject)}</title>
<style>@media only screen and (max-width:620px){{.wrap{{width:100% !important;}}.pad{{padding:32px 22px !important;}}.h1{{font-size:28px !important;}}}}</style>
</head>
<body style="margin:0;padding:0;background:{c['bg']};" bgcolor="{c['bg']}">
<!-- {DESIGN} -->
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:{c['bg']};">{esc(card.get('preheader'))}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{c['bg']}" style="background:{c['bg']};"><tr><td align="center">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;"><tr><td class="pad" style="padding:40px 40px 36px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">

<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td style="font-family:{SANS};font-size:12px;letter-spacing:5px;font-weight:bold;color:{c['ink']};">INSIGHTS</td>
<td align="right" style="font-family:{MONO};font-size:11px;letter-spacing:1px;color:{c['muted']};">No. {card['no']} &nbsp;/&nbsp; {day:%a %d %b}</td>
</tr></table></td></tr>
<tr><td style="padding:12px 0 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="44" height="2" bgcolor="{c['accent']}" style="background:{c['accent']};font-size:0;line-height:0;">&nbsp;</td>
<td height="2" bgcolor="{c['line']}" style="background:{c['line']};font-size:0;line-height:0;">&nbsp;</td></tr></table></td></tr>
{yesterday}
{gap(40)}

<tr><td>{label(topic)}</td></tr>
<tr><td class="h1" style="font-family:{SERIF};font-size:34px;line-height:1.16;letter-spacing:-0.3px;color:{c['ink']};">{esc(plain(card['subject']))}</td></tr>
<tr><td style="padding:16px 0 0;font-family:{SANS};font-size:16px;line-height:1.6;color:{c['body']};">{rich(card['context'], 15)}</td></tr>
{gap(34)}

<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="2" bgcolor="{c['accent']}" style="background:{c['accent']};font-size:0;">&nbsp;</td>
<td style="padding:2px 0 2px 20px;">{label("THE TIP")}
<div style="font-family:{SANS};font-size:19px;line-height:1.42;font-weight:600;color:{c['ink']};">{rich(card['tip'], 17)}</div>
<div style="font-family:{SERIF};font-size:15.5px;line-height:1.55;font-style:italic;color:{c['soft']};padding-top:12px;"><span style="font-style:normal;font-family:{SANS};font-size:12px;letter-spacing:1px;font-weight:bold;color:{c['accent']};">IN PLAIN ENGLISH&nbsp;&nbsp;</span>{rich(card.get('plain', ''), 15)}</div>
</td></tr></table></td></tr>
{gap(26)}

<tr><td style="font-family:{SANS};font-size:15px;line-height:1.5;color:{c['ink']};"><span style="font-family:{MONO};font-size:11px;letter-spacing:2px;font-weight:bold;color:{c['accent']};">TRY IT TODAY &rarr;&nbsp;&nbsp;</span>{rich(try_line, 14)}</td></tr>
{gap(36)}

<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="34" valign="top" style="font-family:{SERIF};font-size:54px;line-height:0.9;color:{c['accent']};">&ldquo;</td>
<td valign="top" style="font-family:{SERIF};font-size:20px;line-height:1.45;font-style:italic;color:{c['ink']};padding-top:4px;">{rich(card['angle'], 17)}</td>
</tr></table></td></tr>
{gap(36)}
{rule()}

<tr><td style="padding:28px 0 28px;">{label("A RIDDLE FOR TOMORROW")}
<div style="font-family:{SERIF};font-size:18px;line-height:1.5;color:{c['ink']};">{esc(rid['q'])}</div>
<div style="font-family:{SANS};font-size:12.5px;line-height:1.6;color:{c['muted']};padding-top:12px;">Hint, select to reveal:&nbsp;
<span style="color:{c['bg']};background:{c['bg']};border-bottom:1px dashed {c['muted']};">&nbsp;{esc(rid['hint'])}&nbsp;</span></div>
<div style="font-family:{SANS};font-size:12.5px;line-height:1.6;color:{c['muted']};padding-top:4px;">The answer opens {nxt} mail at 10:00 IST.</div>
</td></tr>
{rule()}

<tr><td style="padding:22px 0 0;font-family:{SANS};font-size:12px;line-height:1.9;color:{c['muted']};">
Source: <a href="{esc(src_url)}" style="color:{c['ink']};text-decoration:underline;">{esc(src_name)}</a> ({TRUST.get(card.get('trust'), 'checked source')})<br>
<a href="{esc(share)}" style="color:{c['ink']};text-decoration:underline;">Forward to a colleague</a> &nbsp;/&nbsp; <a href="{SITE}" style="color:{c['muted']};text-decoration:underline;">All past insights</a> &nbsp;/&nbsp; <a href="{web}" style="color:{c['muted']};text-decoration:underline;">Open in browser</a><br>
<span style="font-size:11px;">{MARK}, checked before sending. One idea, thirty seconds, every weekday.</span></td></tr>

</table></td></tr></table></td></tr></table>
</body></html>
"""
    return subject, body
