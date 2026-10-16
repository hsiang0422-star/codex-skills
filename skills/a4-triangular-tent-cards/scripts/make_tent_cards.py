#!/usr/bin/env python3
"""Create A4 triangular tent cards with two central display faces."""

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
# Physical folds at 74.25, 148.5, and 222.75 mm; image starts at 5 mm.
FOLD_1 = round((74.25 - 5) * PX_PER_MM)
FOLD_2 = round((148.5 - 5) * PX_PER_MM)
FOLD_3 = round((222.75 - 5) * PX_PER_MM)
INK = '#183247'
MUTED = '#526879'
TEAL = '#176677'
GOLD = '#b68d4e'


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


def choose_name_font(fallback):
    candidates = [
        ('/System/Library/Fonts/Supplemental/Songti.ttc', 7),  # Songti TC Regular
        ('C:/Windows/Fonts/mingliu.ttc', 0),
        ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc', 0),
    ]
    for path, index in candidates:
        if Path(path).is_file():
            return path, index
    return fallback, 0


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


def spaced_name(draw, text, y, size, min_size, max_width, font_path, font_index):
    """Center a name with restrained tracking, including longer titles."""
    for current_size in range(size, min_size - 1, -2):
        font = ImageFont.truetype(font_path, current_size, index=font_index)
        tracking = round(current_size * 0.11)
        advances = [draw.textlength(char, font=font) for char in text]
        width = sum(advances) + tracking * max(0, len(text) - 1)
        if width <= max_width:
            break
    else:
        raise ValueError(f'姓名過長，無法清楚排入桌牌：{text}')
    whole_box = draw.textbbox((0, 0), text, font=font)
    x = (WIDTH - width) / 2
    for char, advance in zip(text, advances):
        draw.text((x, y - whole_box[1]), char, font=font, fill=INK)
        x += advance + tracking


def make_display(school, heading, person, font_path, name_font):
    panel = Image.new('RGB', (WIDTH, FOLD_2 - FOLD_1), 'white')
    draw = ImageDraw.Draw(panel)
    panel_height = panel.height
    draw.rounded_rectangle((58, 47, WIDTH - 58, panel_height - 47),
                           radius=23, outline='#d6e1e6', width=3)
    draw.line((105, 48, WIDTH - 105, 48), fill=GOLD, width=7)
    centered(draw, school, 105, 62, WIDTH - 210, font_path, INK)
    centered(draw, heading, 200, 66, WIDTH - 210, font_path, TEAL)
    draw.line((WIDTH // 2 - 215, 308, WIDTH // 2 + 215, 308),
              fill=GOLD, width=5)

    # Stack the person's designation above their larger, bold name.
    draw.rounded_rectangle((112, 375, WIDTH - 112, 690),
                           radius=25, fill='#f2f7f8', outline='#d9e6e8', width=3)
    role = f"{person['group']}{person['assignment']}"
    title = f"{role}｜{person['position']}"
    title_size = 64
    while title_size >= 38:
        title_font = ImageFont.truetype(font_path, title_size)
        title_box = draw.textbbox((0, 0), title, font=title_font)
        if title_box[2] - title_box[0] <= WIDTH - 420:
            break
        title_size -= 2
    else:
        raise ValueError(f'頭銜過長，無法清楚排入桌牌：{title}')
    draw.text(((WIDTH - (title_box[2] - title_box[0])) / 2,
               420 - title_box[1]), title, font=title_font, fill=TEAL)

    name = person.get('display_name', person['name'])
    spaced_name(draw, name, 520, 132, 78, WIDTH - 420, *name_font)
    draw.line((WIDTH // 2 - 75, 735, WIDTH // 2 + 75, 735),
              fill='#c5d3d9', width=3)
    return panel

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--font', type=str)
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding='utf-8'))
    school = data.get('school', '國立臺南特殊教育學校')
    heading = data.get('heading', '校園防災應變編組')
    people = data['people']
    if not people:
        raise SystemExit('people 至少需要一筆資料。')
    required = ('group', 'assignment', 'position', 'name')
    for person in people:
        if any(not str(person.get(key, '')).strip() for key in required):
            raise SystemExit('每人均需填寫 group、assignment、position、name。')

    font_path = choose_font(args.font)
    name_font = choose_name_font(font_path)
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.top_margin = section.bottom_margin = Mm(5)
    section.left_margin = section.right_margin = Mm(5)
    section.header_distance = section.footer_distance = Mm(0)

    with TemporaryDirectory() as tmp:
        for i, person in enumerate(people):
            page = Image.new('RGB', (WIDTH, HEIGHT), 'white')
            display = make_display(school, heading, person, font_path, name_font)
            # The central pair folds into a V. Invert the upper face so both
            # sides read upright after folding at the middle crease.
            page.paste(display.rotate(180), (0, FOLD_1))
            page.paste(display, (0, FOLD_2))
            draw = ImageDraw.Draw(page)
            centered(draw, '底座上段', FOLD_1 // 2 - 22, 48,
                     WIDTH - 130, font_path, '#adb5ba')
            centered(draw, '底座下段｜與上段重疊固定',
                     FOLD_3 + (HEIGHT - FOLD_3) // 2 - 22, 48,
                     WIDTH - 130, font_path, '#adb5ba')
            for y in (FOLD_1, FOLD_2, FOLD_3):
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
        doc.core_properties.title = '國立臺南特殊教育學校校園防災應變編組桌牌'
        doc.core_properties.subject = 'A4 中間雙面展示，上下底座重疊'
        doc.save(args.output)


if __name__ == '__main__':
    main()
