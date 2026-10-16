#!/usr/bin/env python3
"""Create A4 portrait, four-panel triangular tent cards from JSON."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Mm


PX_PER_MM = 300 / 25.4
WIDTH = round(200 * PX_PER_MM)
HEIGHT = round(287 * PX_PER_MM)
# Physical fold positions: 74.25, 148.5, and 222.75 mm from page top.
# The printable image begins 5 mm from the page top.
FOLD_1 = round((74.25 - 5) * PX_PER_MM)
FOLD_2 = round((148.5 - 5) * PX_PER_MM)
FOLD_3 = round((222.75 - 5) * PX_PER_MM)
INK = '#152534'
MUTED = '#41515d'


def choose_font(explicit):
    candidates = [
        explicit,
        '/System/Library/Fonts/STHeiti Medium.ttc',
        'C:/Windows/Fonts/msjh.ttc',
        'C:/Windows/Fonts/msjhbd.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    raise SystemExit('找不到繁體中文字型，請以 --font 指定字型檔。')


def draw_centered(draw, text, y, size, max_width, font_path, color=INK):
    while size >= 35:
        font = ImageFont.truetype(font_path, size)
        box = draw.textbbox((0, 0), text, font=font)
        if box[2] - box[0] <= max_width:
            break
        size -= 2
    else:
        raise ValueError(f'文字過長，無法清楚排入桌牌：{text}')
    draw.text(((WIDTH - (box[2] - box[0])) / 2, y - box[1]), text,
              font=font, fill=color)


def make_panel(event_lines, person, height, font_path):
    panel = Image.new('RGB', (WIDTH, height), 'white')
    draw = ImageDraw.Draw(panel)
    for i, line in enumerate(event_lines):
        size = 46 if i == 0 else (61 if i == len(event_lines) - 1 else 54)
        draw_centered(draw, line, 40 + i * 64, size, WIDTH - 120,
                      font_path, MUTED if i == 0 else INK)
    draw.line((770, 310, WIDTH - 770, 310), fill='#bfc7cd', width=3)
    draw_centered(draw, person['organization'], 353, 86, WIDTH - 130,
                  font_path, MUTED)
    draw_centered(draw, person['name'], 475, 181, WIDTH - 130,
                  font_path)
    draw_centered(draw, person['title'], 680, 80, WIDTH - 130,
                  font_path, MUTED)
    return panel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--font', type=str)
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding='utf-8'))
    lines = data['event_lines']
    people = data['people']
    if not 1 <= len(lines) <= 4 or not people:
        raise SystemExit('event_lines 需有 1 至 4 行，people 至少 1 人。')
    for person in people:
        if any(not str(person.get(key, '')).strip()
               for key in ('organization', 'name', 'title')):
            raise SystemExit('每人均需填寫 organization、name、title。')

    font_path = choose_font(args.font)
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.top_margin = section.bottom_margin = Mm(5)
    section.left_margin = section.right_margin = Mm(5)
    section.header_distance = section.footer_distance = Mm(0)

    with TemporaryDirectory() as tmp:
        for i, person in enumerate(people):
            page = Image.new('RGB', (WIDTH, HEIGHT), 'white')
            page.paste(make_panel(lines, person, FOLD_1, font_path).rotate(180),
                       (0, 0))
            page.paste(make_panel(lines, person, FOLD_2 - FOLD_1,
                                  font_path), (0, FOLD_1))
            draw = ImageDraw.Draw(page)
            for y in (FOLD_1, FOLD_2, FOLD_3):
                draw.line((0, y, WIDTH, y), fill='#c6cdd1', width=2)
            draw_centered(draw, '底面 1', FOLD_2 + 390, 66, WIDTH - 130,
                          font_path, '#adb5ba')
            draw_centered(draw, '底面 2　與底面 1 重疊', FOLD_3 + 320, 55,
                          WIDTH - 130,
                          font_path, '#adb5ba')
            image_path = Path(tmp) / f'card_{i + 1}.png'
            page.save(image_path, dpi=(300, 300), optimize=True)
            p = doc.add_paragraph()
            if i:
                p.paragraph_format.page_break_before = True
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = 0
            p.paragraph_format.space_after = 0
            p.paragraph_format.line_spacing = 1
            p.add_run().add_picture(str(image_path), width=Mm(200),
                                    height=Mm(287))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        doc.core_properties.title = 'A4 四等份三角桌牌'
        doc.save(args.output)


if __name__ == '__main__':
    main()
