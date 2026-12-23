import os
from PIL import Image, ImageDraw, ImageFont

def create_terminal_image(
    filename,
    title,
    lines,
    width=880,
    font_size=15,
    padding_x=24,
    padding_y=18,
    line_spacing=6,
    scale=2
):
    consola_path = "C:/Windows/Fonts/consola.ttf"
    consolab_path = "C:/Windows/Fonts/consolab.ttf"
    segoe_path = "C:/Windows/Fonts/segoeui.ttf"

    font = ImageFont.truetype(consola_path, font_size * scale)
    font_bold = ImageFont.truetype(consolab_path, font_size * scale)
    title_font = ImageFont.truetype(segoe_path, 12 * scale)

    line_height = int((font_size + line_spacing) * scale)
    content_height = len(lines) * line_height
    header_height = int(38 * scale)
    
    window_w = width * scale
    window_h = header_height + (padding_y * 2 * scale) + content_height

    margin = int(14 * scale)
    img_w = window_w + (margin * 2)
    img_h = window_h + (margin * 2)

    img = Image.new("RGBA", (img_w, img_h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    x0, y0 = margin, margin
    x1, y1 = margin + window_w, margin + window_h
    corner_r = int(10 * scale)

    for i in range(margin):
        alpha = int(22 * ((margin - i) / margin) ** 1.8)
        shadow_rect = [x0 - i, y0 - i + int(4 * scale), x1 + i, y1 + i + int(4 * scale)]
        draw.rounded_rectangle(shadow_rect, radius=corner_r + i, fill=(15, 23, 42, alpha))

    body_bg = (24, 24, 37, 255)
    header_bg = (30, 30, 46, 255)
    border_color = (69, 71, 90, 255)

    draw.rounded_rectangle([x0, y0, x1, y1], radius=corner_r, fill=body_bg, outline=border_color, width=max(1, int(1.2 * scale)))

    header_rect = [x0, y0, x1, y0 + header_height]
    draw.rounded_rectangle(header_rect, radius=corner_r, fill=header_bg)
    draw.rectangle([x0, y0 + corner_r, x1, y0 + header_height], fill=header_bg)
    draw.line([x0, y0 + header_height, x1, y0 + header_height], fill=border_color, width=max(1, int(1 * scale)))

    dot_r = int(6 * scale)
    dot_y = y0 + int(header_height / 2)
    dot_x_start = x0 + int(16 * scale)
    dot_spacing = int(18 * scale)

    dots = [
        ((243, 139, 168), (235, 96, 137)),
        ((249, 226, 175), (230, 196, 130)),
        ((166, 227, 161), (138, 209, 132)),
    ]

    for idx, (dot_fill, dot_outline) in enumerate(dots):
        cx = dot_x_start + (idx * dot_spacing)
        draw.ellipse([cx - dot_r, dot_y - dot_r, cx + dot_r, dot_y + dot_r], fill=dot_fill, outline=dot_outline, width=max(1, int(0.8 * scale)))

    bbox = draw.textbbox((0, 0), title, font=title_font)
    title_w = bbox[2] - bbox[0]
    title_h = bbox[3] - bbox[1]
    title_x = x0 + int((window_w - title_w) / 2)
    title_y = y0 + int((header_height - title_h) / 2) - int(1 * scale)
    draw.text((title_x, title_y), title, font=title_font, fill=(166, 173, 200, 255))

    curr_y = y0 + header_height + (padding_y * scale)
    text_x_start = x0 + (padding_x * scale)

    for line in lines:
        if isinstance(line, str):
            segments = [(line, (205, 214, 244), False)]
        else:
            segments = line

        curr_x = text_x_start
        for item in segments:
            if len(item) == 2:
                text, color = item
                is_bold = False
            else:
                text, color, is_bold = item

            active_font = font_bold if is_bold else font
            draw.text((curr_x, curr_y), text, font=active_font, fill=color)
            
            t_bbox = draw.textbbox((0, 0), text, font=active_font)
            curr_x += (t_bbox[2] - t_bbox[0])

        curr_y += line_height

    os.makedirs(os.path.dirname(filename), exist_ok=True)
    img.save(filename, "PNG", dpi=(144, 144))
    print(f"Generated: {filename} ({img_w}x{img_h})")

if __name__ == "__main__":
    prompt_seg = [
        ("student@lab-pc", (137, 180, 250), True),
        (":", (108, 112, 134), False),
        ("~/c_practicals", (180, 190, 254), True),
        ("$ ", (203, 166, 247), True),
    ]
    
    test_lines = [
        prompt_seg + [("gcc -Wall -Wextra q1.c -o q1", (205, 214, 244), False)],
        prompt_seg + [("./q1", (166, 227, 161), True)],
        [("Enter the upper limit (N): ", (137, 220, 235), False), ("25", (249, 226, 175), True)],
        [("", (205, 214, 244), False)],
        [("Odd numbers from 1 to 25 are:", (166, 227, 161), False)],
        [("1  3  5  7  9  11  13  15  17  19  21  23  25", (245, 224, 220), True)],
        [("", (205, 214, 244), False)],
        prompt_seg + [("█", (205, 214, 244), False)]
    ]
    
    create_terminal_image(
        "images/test_q1.png",
        "bash - student@lab-pc: ~/c_practicals (gcc 16.2.0)",
        test_lines
    )
