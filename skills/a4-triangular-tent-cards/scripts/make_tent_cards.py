#!/usr/bin/env python3
"""Create centered-display A4 triangular tent cards from a JSON roster."""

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
# Physical page folds at 80 mm and 217 mm. The image has a 5 mm page margin.
FOLD_TOP = round(75 * PX_PER_MM)
FOLD_BOTTOM = round(212 * PX_PER_MM)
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


def centered(draw, text, y, size, max_width, font_path, color=INK):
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


def make_display(heading, person, font_path):
    height = FOLD_BOTTOM - FOLD_TOP
    panel = Image.new('RGB', (WIDTH, height), 'white')
    draw = ImageDraw.Draw(panel)
    centered(draw, heading, 165, 58, WIDTH - 140, font_path, MUTED)
    draw.line((760, 290, WIDTH - 760, 290), fill='#bfc7cd', width=3)
    centered(draw, person['group'], 430, 112, WIDTH - 140, font_path)
    centered(draw, person['assignment'], 640, 82, WIDTH - 140,
             font_path, MUTED)
    centered(draw, person['position'], 850, 88, WIDTH - 140,
             font_path, MUTED)
    centered(draw, person['name'], 1085, 205, WIDTH - 140, font_path)
    return panel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--font', type=str)
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding='utf-8'))
    heading = data.get('heading', '校園防災應變編組')
    people = data['people']
    if not people:
        raise SystemExit('people 至少需要一筆資料。')
    required = ('group', 'assignment', 'position', 'name')
    for person in people:
        if any(not str(person.get(key, '')).strip() for key in required):
            raise SystemExit('每人均需填寫 group、assignment、position、name。')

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
            # Center panel is the front display. Top and bottom panels fold
            # behind it and overlap to make the triangular support.
            page.paste(make_display(heading, person, font_path),
                       (0, FOLD_TOP))
            draw = ImageDraw.Draw(page)
            centered(draw, '底座上段', round(FOLD_TOP / 2) - 35, 52,
                     WIDTH - 130, font_path, '#adb5ba')
            centered(draw, '底座下段｜與上段重疊固定',
                     FOLD_BOTTOM + round((HEIGHT - FOLD_BOTTOM) / 2) - 35,
                     52, WIDTH - 130, font_path, '#adb5ba')
            for y in (FOLD_TOP, FOLD_BOTTOM):
                draw.line((0, y, WIDTH, y), fill='#c6cdd1', width=2)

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
        doc.core_properties.title = '校園防災應變編組桌牌'
        doc.core_properties.subject = 'A4 中央展示面，上下底座重疊'
        doc.save(args.output)


if __name__ == '__main__':
    main()
