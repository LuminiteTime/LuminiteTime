"""Drawing primitives shared by all cards: themes, animation, text, squares."""
import base64
import json
from dataclasses import dataclass
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ICONS = json.loads((ASSETS / "data" / "icons.json").read_text())
CHAR_WIDTH = 0.6  # JetBrains Mono advance, in em
CYCLE = 16  # seconds: build, hold, clear, build again. Delays must stay under CYCLE * 25% to clear in time


@dataclass(frozen=True)
class Theme:
    name: str
    card: str
    border: str
    text: str
    muted: str
    accent: str
    levels: tuple  # contribution squares, from empty to busiest
    tones: tuple  # portrait, from shadow to light
    languages: tuple


DARK = Theme(
    name="dark", card="#020909", border="#062524", text="#e6f0ef", muted="#899b9a", accent="#03c1bd",
    levels=("#041716", "#004240", "#037875", "#0daca9", "#03ddd8"),
    tones=("#002e2d", "#014c4a", "#02706d", "#129592", "#12b3af", "#0dcfca", "#24e7e2"),
    languages=("#0ab2ae", "#ddeceb", "#3cdad6", "#037875", "#3b6361", "#172f2d"),
)
LIGHT = Theme(
    name="light", card="#eef7f7", border="#cee5e4", text="#042322", muted="#657d7b", accent="#07928e",
    levels=("#dcefee", "#9ce0dc", "#08c2be", "#07928e", "#07615f"),
    tones=("#005553", "#096d6b", "#068582", "#109a97", "#0db6b2", "#5ed1cd", "#afe5e2"),
    languages=("#07928e", "#113130", "#3dcbc7", "#07615f", "#92acab", "#c3dcda"),
)

STYLE = f"""
text{{font-family:'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace;white-space:pre}}
.b{{font-weight:700}}
.pop,.show,.flip,.spark,.veil,.glow,.blink{{animation:{CYCLE}s infinite both;transform-box:fill-box;transform-origin:center}}
.pop{{animation-name:pop}}.show{{animation-name:show}}.flip{{animation-name:flip}}
.spark{{animation-name:spark;opacity:0}}.veil{{animation-name:veil}}
.glow{{animation-name:glow;opacity:0}}.blink{{animation-name:blink;animation-duration:1.6s}}
@keyframes pop{{0%{{opacity:0;transform:scale(.15)}}2.5%,72%{{opacity:1;transform:none}}75%,100%{{opacity:0;transform:scale(.15)}}}}
@keyframes show{{0%{{opacity:0}}2.5%,72%{{opacity:1}}75%,100%{{opacity:0}}}}
@keyframes flip{{0%{{opacity:0;transform:scaleX(0)}}3%,72%{{opacity:1;transform:none}}75%,100%{{opacity:0;transform:scaleX(0)}}}}
@keyframes spark{{0%{{opacity:0;transform:scale(.15)}}2.5%,42%{{opacity:1;transform:none}}43%,100%{{opacity:0}}}}
@keyframes veil{{0%,68%{{opacity:0}}68.1%,100%{{opacity:1}}}}
@keyframes glow{{0%,34%{{opacity:0}}37%,52%{{opacity:1}}56%,100%{{opacity:0}}}}
@keyframes blink{{0%,100%{{opacity:.25}}40%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def _font_face(weight, file_name):
    data = base64.b64encode((ASSETS / "fonts" / file_name).read_bytes()).decode()
    return (f"@font-face{{font-family:'JetBrains Mono';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")


FONTS = _font_face(400, "JetBrainsMono-Regular.woff2") + _font_face(700, "JetBrainsMono-Bold.woff2")


def document(width, height, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height}" width="{width:g}" '
            f'height="{height}" role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f"<style>{FONTS}{STYLE}</style>{''.join(body)}</svg>\n")


def panel(theme, x, y, width, height):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{width - 1}" height="{height - 1}" rx="10" '
            f'fill="{theme.card}" stroke="{theme.border}"/>')


def square(x, y, size, fill, animation="", delay=0.0, extra=""):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:g}" height="{size:g}" rx="{size * .18:.1f}" '
            f'fill="{fill}"{animated(animation, delay)}{extra}/>')


def text(x, y, content, fill, size=14, bold=False, anchor="start", animation="", delay=0.0):
    classes = " ".join(filter(None, ["b" if bold else "", animation]))
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:g}" fill="{fill}" text-anchor="{anchor}"'
            f"{animated(classes, delay)}>{escape(content)}</text>")


def animated(classes, delay=0.0):
    timing = f' style="animation-delay:{delay:.2f}s"' if delay else ""
    return (f' class="{classes}"' if classes else "") + timing


def icon(theme, name, x, y, size):
    glyph = ICONS[name]
    fill = glyph["color"] or theme.text
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.3f})" fill="{fill}" d="{glyph["path"]}"/>'


def heading(theme, x, y, title, command=""):
    parts = [square(x, y - 10, 11, theme.accent), text(x + 20, y, title, theme.text, 16, bold=True)]
    if command:
        parts.append(text(x + 32 + text_width(title, 16), y, command, theme.muted, 13))
    return "".join(parts)


def text_width(content, size):
    return len(content) * size * CHAR_WIDTH
