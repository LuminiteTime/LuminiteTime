"""One function per card. Each takes a theme and returns a complete SVG document."""
import hashlib
import math
import random
import textwrap
from datetime import date

import profile_content as profile
from github_stats import current_streak, longest_streak
from svg_kit import (ASSETS, CYCLE, animated, document, heading, icon, panel, square, text, text_width)

WIDTH = 880
GAP = 12  # between cards, drawn inside the images because README images cannot have margins
PROJECT_COLUMNS = 2
PORTRAIT = (ASSETS / "data" / "portrait.txt").read_text().split()
BOOK_PATH = ("M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h"
             "1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v"
             "6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1"
             "-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z")
# ponytail: only the letters of the current name; add glyphs when NAME changes.
GLYPHS = {
    "M": ("X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"),
    "I": ("XXX", ".X.", ".X.", ".X.", ".X.", ".X.", "XXX"),
    "K": ("X...X", "X..X.", "X.X..", "XX...", "X.X..", "X..X.", "X...X"),
    "H": ("X...X", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"),
    "A": (".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"),
    "L": ("X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"),
}


def hero(theme):
    height = 336
    body = [panel(theme, 0, 0, WIDTH, height), *_portrait(theme, 30, 20, 5.8), *_name(theme, 322, 74, 532)]
    body += [
        text(322, 222, profile.TAGLINE, theme.text, 17, bold=True, animation="show", delay=3.4),
        f"<g{animated('show', 3.7)}>",
        square(322, 240, 10, theme.accent), text(340, 250, profile.LOCATION, theme.muted, 14), "</g>",
    ]
    return _full_card(height, f"{profile.NAME.title()}: {profile.TAGLINE}, {profile.LOCATION}", body)


def _portrait(theme, left, top, pitch):
    rng = random.Random(7)
    groups = [[] for _ in range(40)]
    for row, line in enumerate(PORTRAIT):
        for column, tone in enumerate(line):
            if tone != ".":
                cell = square(left + column * pitch, top + row * pitch, pitch - .8, theme.tones[int(tone)])
                rng.choice(groups).append(cell)
    return [f"<g{animated('show', .1 + index * .05)}>{''.join(cells)}</g>" for index, cells in enumerate(groups)]


def _name(theme, left, top, width):
    """The whole grid fills with random squares, then columns settle into letters left to right."""
    rng = random.Random(3)
    rows = [".".join(GLYPHS[letter][row] for letter in profile.NAME) for row in range(7)]
    pitch = width / len(rows[0])
    parts = []
    for column in range(len(rows[0])):
        settled_at = 1.6 + column * .05
        x = left + column * pitch
        noise = []
        for row in range(7):
            y = top + row * pitch
            parts.append(square(x, y, pitch - 2, theme.levels[0]))
            noise.append(square(x, y, pitch - 2, rng.choice(theme.levels[1:]), "spark", rng.uniform(.05, 1.1)))
            if rows[row][column] == "X":
                parts.append(square(x, y, pitch - 2, theme.accent, "pop", settled_at))
        parts.append(f"<g{animated('veil', settled_at - CYCLE)}>{''.join(noise)}</g>")
    return parts


def about(theme, today):
    row_height, top = 36, 76
    height = top + row_height * len(profile.ABOUT)
    body = [panel(theme, 0, 0, WIDTH, height), heading(theme, 26, 36, "about", "git log --graph")]
    for index, (day, message) in enumerate(profile.ABOUT):
        y = top + index * row_height
        body.append(f"<g{animated('show', .3 + index * .4)}>")
        if index < len(profile.ABOUT) - 1:
            body.append(f'<path d="M36 {y}v{row_height}" stroke="{theme.accent}" stroke-width="2.5"/>')
        body.append(_commit_node(theme, 36, y, is_head=index == 0))
        body += _commit_text(theme, 62, y + 5, message, is_head=index == 0)
        body += [text(WIDTH - 26, y + 5, relative_date(day, today), theme.muted, 12, anchor="end"), "</g>"]
    return _full_card(height, "About: " + "; ".join(message for _, message in profile.ABOUT), body)


def _commit_node(theme, center_x, center_y, is_head):
    fill = theme.card if is_head else theme.accent
    return (f'<rect x="{center_x - 6}" y="{center_y - 6}" width="12" height="12" rx="3" fill="{fill}" '
            f'stroke="{theme.accent}" stroke-width="2.5"/>')


def _commit_text(theme, x, y, message, is_head):
    size = 14.5
    parts = [text(x, y, hashlib.sha1(message.encode()).hexdigest()[:7], theme.muted, size)]
    x += text_width("0" * 8, size)
    if is_head:
        head = "(HEAD → main) "
        parts.append(text(x, y, head, theme.accent, size, bold=True))
        x += text_width(head, size)
    return parts + [text(x, y, message, theme.text, size, bold=True)]


def relative_date(day, today):
    age = (today - day).days
    if age < 1:
        return "today"
    if age < 7:
        return "this week"
    if age < 14:
        return "last week"
    return f"{day:%b %Y}" if age < 365 else str(day.year)


def stack(theme):
    columns, cell_width, cell_height, top = 8, 104, 88, 62
    height = top + cell_height * math.ceil(len(profile.STACK) / columns) + 8
    body = [panel(theme, 0, 0, WIDTH, height),
            heading(theme, 26, 36, "stack", f"ls ~/stack | wc -l  {len(profile.STACK)}")]
    for index, (icon_name, label) in enumerate(profile.STACK):
        center = 24 + cell_width * (index % columns + .5)
        y = top + cell_height * (index // columns)
        body += [f"<g{animated('flip', .3 + index * .11)}>", icon(theme, icon_name, center - 18, y + 8, 36),
                 text(center, y + 66, label, theme.text, 12, bold=True, anchor="middle"), "</g>"]
    return _full_card(height, "Stack: " + ", ".join(label for _, label in profile.STACK), body)


def stats(theme, numbers):
    height, left_width = 296, 540
    languages_x = left_width + 16
    body = [panel(theme, 0, 0, left_width, height), heading(theme, 26, 36, "stats"),
            panel(theme, languages_x, 0, WIDTH - languages_x, height),
            heading(theme, languages_x + 22, 36, "languages")]
    peak = max(value for _, value in numbers.counters)
    for index, (label, value) in enumerate(numbers.counters):
        body += _bar(theme, 74 + index * 98, label, value, bar_segments(value, peak))
    body += _waffle(theme, languages_x + 22, 86, numbers.languages)
    summary = ", ".join(f"{value} {label}" for label, value in numbers.counters)
    return _full_card(height, "Stats: " + summary, body)


def bar_segments(value, peak, tallest=14):
    """Log scale: otherwise a big counter flattens all the others."""
    if not value:
        return 0
    return max(1, round(tallest * math.log1p(value) / math.log1p(peak)))


def _bar(theme, center, label, value, segments):
    bottom, pitch, width = 248, 11.5, 58
    parts = [text(center, bottom + 24, label, theme.muted, 13, anchor="middle")]
    for index in range(segments):
        from_top = segments - 1 - index
        tone = theme.levels[4] if from_top < 2 else theme.levels[3] if from_top < 7 else theme.levels[2]
        parts.append(f'<rect x="{center - width / 2:.1f}" y="{bottom - (index + 1) * pitch:.1f}" width="{width}" '
                     f'height="{pitch - 1.5}" rx="2" fill="{tone}"{animated("pop", .3 + index * .12)}/>')
    parts.append(text(center, bottom - segments * pitch - 9, f"{value:,}", theme.text, 16, bold=True,
                      anchor="middle", animation="show", delay=.3 + segments * .12))
    return parts


def _waffle(theme, left, top, languages):
    pitch = 14.4
    parts = []
    cells = waffle_cells([share for _, share in languages])
    for index, language in enumerate(cells):
        x, y = left + index % 10 * pitch, top + index // 10 * pitch
        parts.append(square(x, y, pitch - 1.8, theme.languages[language], "pop", .3 + index * .025))
    for index, (name, share) in enumerate(languages):
        y = top + 11 + index * 25
        parts += [f"<g{animated('show', .5 + index * .4)}>",
                  square(left + 156, y - 9, 10, theme.languages[index]),
                  text(left + 172, y, name, theme.text, 11.5, bold=True),
                  text(WIDTH - 18, y, f"{share:.0%}", theme.muted, 11.5, anchor="end"), "</g>"]
    return parts


def waffle_cells(shares, size=100):
    """Largest remainder method: the cells always add up to the full square."""
    if not shares:
        return []
    counts = [math.floor(share * size) for share in shares]
    by_remainder = sorted(range(len(shares)), key=lambda i: shares[i] * size - counts[i], reverse=True)
    for index in by_remainder[:size - sum(counts)]:
        counts[index] += 1
    return [index for index, count in enumerate(counts) for _ in range(count)]


def streak(theme, numbers):
    height, left, top, pitch = 200, 70, 78, 11.3
    days = [day for week in numbers.weeks for day in week]
    longest = longest_streak(days)
    highlighted = {day.date for day in longest}
    body = [panel(theme, 0, 0, WIDTH, height), heading(theme, 26, 36, "streak")]
    body += [text(26, top + row * pitch + 9, name, theme.muted, 10) for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri"))]
    body += _month_labels(theme, numbers.weeks, left, top - 9, pitch)
    glow = []
    for column, week in enumerate(numbers.weeks):
        for day in week:
            x, y = left + column * pitch, top + day.weekday * pitch
            body.append(square(x, y, pitch - 1.6, theme.levels[0]))
            if day.level:
                body.append(square(x, y, pitch - 1.6, theme.levels[day.level], "pop", .2 + column * .045))
            if day.date in highlighted:
                glow.append(square(x, y, pitch - 1.6, theme.accent, extra=f' stroke="{theme.text}" stroke-width="1.2"'))
    body.append(f"<g{animated('glow')}>{''.join(glow)}</g>")
    body += _streak_totals(theme, numbers.contributions, current_streak(days), longest)
    return _full_card(height, f"{numbers.contributions} contributions in the last year, "
                              f"longest streak {len(longest)} days", body)


def _month_labels(theme, weeks, left, y, pitch):
    labels, previous = [], None
    for column, week in enumerate(weeks[:-1]):
        month = week[0].date.month
        if month != previous and (previous is not None or weeks[2][0].date.month == month):
            labels.append(text(left + column * pitch, y, f"{week[0].date:%b}", theme.muted, 10))
        previous = month
    return labels


def _streak_totals(theme, contributions, current, longest):
    rows = [(f"{contributions:,}", "contributions last year", theme.accent),
            (_days(current), _period("current streak", current), theme.text),
            (_days(longest), _period("longest streak", longest), theme.text)]
    parts = []
    for index, (value, caption, color) in enumerate(rows):
        y = 58 + index * 44
        parts += [f"<g{animated('show', 1.2 + index * .6)}>", text(690, y, value, color, 16, bold=True),
                  text(690, y + 15, caption, theme.muted, 9.6), "</g>"]
    return parts


def _days(streak_days):
    return f"{len(streak_days)} day{'' if len(streak_days) == 1 else 's'}"


def _period(caption, streak_days):
    if not streak_days:
        return caption
    first, last = streak_days[0].date, streak_days[-1].date
    period = f"{first:%b} {first.day}"
    return f"{caption} {period}" if first == last else f"{caption} {period} – {last:%b} {last.day}"


def projects_heading(theme):
    return document(WIDTH, 44, "Projects", [heading(theme, 26, 29, "projects", "gh repo list --pinned")])


def project(theme, position, repository, description, language, tech):
    height, width, name = 148, _tile_width(PROJECT_COLUMNS), repository.split("/")[1]
    size = min(16, 280 / text_width(name, 1))
    badge_x = 50 + text_width(name, size) + 10
    body = [panel(theme, 0, 0, width, height),
            f'<path transform="translate(22 22)" fill="{theme.muted}" fill-rule="evenodd" d="{BOOK_PATH}"/>',
            text(48, 36, name, theme.accent, size, bold=True), *_pill(theme, badge_x, 35, "Public", 9.5)]
    body += [square(372 + index * 10, 52, 8, theme.levels[index + 1], "blink", index * .2) for index in range(4)]
    body += [text(22, 68 + index * 19, line, theme.muted, 12.5)
             for index, line in enumerate(textwrap.wrap(description, 45))]
    body += [square(22, 113, 11, theme.accent), text(40, 123, language, theme.text, 12.5, bold=True)]
    x = 40 + text_width(language, 12.5) + 16
    for label in tech:
        body += _pill(theme, x, 123, label, 10.5)
        x += text_width(label, 10.5) + 24
    return _tile(PROJECT_COLUMNS, position, height, f"{name}: {description}", body)


def _pill(theme, x, baseline, label, size):
    return [f'<rect x="{x:.1f}" y="{baseline - size - 2:.1f}" width="{text_width(label, size) + 14:.1f}" '
            f'height="{size + 7:g}" rx="{(size + 7) / 2:g}" fill="none" stroke="{theme.border}"/>',
            text(x + 7, baseline, label, theme.text, size)]


def link(theme, position, icon_name, label):
    columns, height, label_width = len(profile.LINKS), 64, text_width(label, 15)
    left = (_tile_width(columns) - 34 - label_width) / 2
    body = [panel(theme, 0, 0, _tile_width(columns), height), icon(theme, icon_name, left, 20, 24),
            text(left + 34, 35, label, theme.text, 15, bold=True)]
    dashes = int(label_width // 8)
    body += [square(left + 34 + index * 8, 42, 5, theme.accent, "blink", index * .12) for index in range(dashes)]
    return _tile(columns, position, height, label, body)


def _tile_width(columns):
    return (WIDTH - GAP * (columns - 1)) / columns


def _tile(columns, position, height, title, body):
    """One of several equal images in a row; their outer edges line up with the full-width cards."""
    slot = WIDTH / columns
    offset = position % columns * (_tile_width(columns) + GAP - slot)
    return document(slot, height + GAP, title, [f'<g transform="translate({offset:g} 0)">', *body, "</g>"])


def _full_card(height, title, body):
    return document(WIDTH, height + GAP, title, body)


def push(theme, contributions):
    height, cells, pitch = 116, 48, 13.6
    body = [panel(theme, 0, 0, WIDTH, height), text(26, 36, "$", theme.accent, 15, bold=True),
            text(44, 36, "git push origin main", theme.text, 15, bold=True),
            text(26, 60, f"Writing objects: 100% ({contributions:,}/{contributions:,}), done.", theme.muted, 13)]
    for index in range(cells):
        color = theme.levels[4] if index >= cells - 7 else theme.levels[3]
        body.append(square(26 + index * pitch, 76, pitch - 2, color, "pop", .3 + index * .06))
    body.append(text(WIDTH - 26, 86, "Everything up-to-date", theme.accent, 12, anchor="end", animation="show", delay=3.4))
    return _full_card(height, "git push origin main: everything up-to-date", body)


def all_cards(theme, numbers, today: date):
    cards = {
        "hero": hero(theme),
        "about": about(theme, today),
        "stack": stack(theme),
        "stats": stats(theme, numbers),
        "streak": streak(theme, numbers),
        "projects": projects_heading(theme),
        "push": push(theme, numbers.contributions),
    }
    cards |= {f"project-{index}": project(theme, index, *entry) for index, entry in enumerate(profile.PROJECTS)}
    cards |= {f"link-{icon_name}": link(theme, index, icon_name, label)
              for index, (icon_name, label, _) in enumerate(profile.LINKS)}
    return cards
