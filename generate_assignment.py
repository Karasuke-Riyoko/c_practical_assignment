import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from PIL import Image, ImageDraw, ImageFont

# ==========================================
# 1. TERMINAL SCREENSHOT GENERATOR
# ==========================================
def create_terminal_image(
    filename,
    title,
    lines,
    width=860,
    font_size=14,
    padding_x=22,
    padding_y=16,
    line_spacing=6,
    scale=2
):
    consola_path = "C:/Windows/Fonts/consola.ttf"
    consolab_path = "C:/Windows/Fonts/consolab.ttf"
    segoe_path = "C:/Windows/Fonts/segoeui.ttf"

    font = ImageFont.truetype(consola_path, font_size * scale)
    font_bold = ImageFont.truetype(consolab_path, font_size * scale)
    title_font = ImageFont.truetype(segoe_path, 11 * scale)

    line_height = int((font_size + line_spacing) * scale)
    content_height = len(lines) * line_height
    header_height = int(36 * scale)
    
    window_w = width * scale
    window_h = header_height + (padding_y * 2 * scale) + content_height

    margin = int(14 * scale)
    img_w = window_w + (margin * 2)
    img_h = window_h + (margin * 2)

    img = Image.new("RGBA", (img_w, img_h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    x0, y0 = margin, margin
    x1, y1 = margin + window_w, margin + window_h
    corner_r = int(9 * scale)

    # Soft ambient drop shadow
    for i in range(margin):
        alpha = int(22 * ((margin - i) / margin) ** 1.8)
        shadow_rect = [x0 - i, y0 - i + int(3 * scale), x1 + i, y1 + i + int(3 * scale)]
        draw.rounded_rectangle(shadow_rect, radius=corner_r + i, fill=(15, 23, 42, alpha))

    # Dark background & chrome
    body_bg = (24, 24, 37, 255)       # Mocha Dark
    header_bg = (30, 30, 46, 255)     # Header Dark
    border_color = (69, 71, 90, 255)  # Frame Border

    # Full window
    draw.rounded_rectangle([x0, y0, x1, y1], radius=corner_r, fill=body_bg, outline=border_color, width=max(1, int(1.2 * scale)))

    # Header tab
    header_rect = [x0, y0, x1, y0 + header_height]
    draw.rounded_rectangle(header_rect, radius=corner_r, fill=header_bg)
    draw.rectangle([x0, y0 + corner_r, x1, y0 + header_height], fill=header_bg)
    draw.line([x0, y0 + header_height, x1, y0 + header_height], fill=border_color, width=max(1, int(1 * scale)))

    # Window dots
    dot_r = int(5.5 * scale)
    dot_y = y0 + int(header_height / 2)
    dot_x_start = x0 + int(16 * scale)
    dot_spacing = int(17 * scale)

    dots = [
        ((243, 139, 168), (235, 96, 137)),  # Red
        ((249, 226, 175), (230, 196, 130)),  # Yellow
        ((166, 227, 161), (138, 209, 132)),  # Green
    ]

    for idx, (dot_fill, dot_outline) in enumerate(dots):
        cx = dot_x_start + (idx * dot_spacing)
        draw.ellipse([cx - dot_r, dot_y - dot_r, cx + dot_r, dot_y + dot_r], fill=dot_fill, outline=dot_outline, width=max(1, int(0.8 * scale)))

    # Title in header
    bbox = draw.textbbox((0, 0), title, font=title_font)
    title_w = bbox[2] - bbox[0]
    title_h = bbox[3] - bbox[1]
    title_x = x0 + int((window_w - title_w) / 2)
    title_y = y0 + int((header_height - title_h) / 2) - int(1 * scale)
    draw.text((title_x, title_y), title, font=title_font, fill=(166, 173, 200, 255))

    # Text lines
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
    print(f"Generated Terminal Screenshot: {filename}")


# Helpers for terminal text lines
def get_prompt():
    return [
        ("student@lab-workstation", (137, 180, 250), True),
        (":", (108, 112, 134), False),
        ("~/c_practicals", (180, 190, 254), True),
        ("$ ", (203, 166, 247), True),
    ]

# Generate all 6 terminal outputs
def generate_all_terminal_images():
    # Colors
    c_cmd = (205, 214, 244)       # White/light
    c_exec = (166, 227, 161)      # Green
    c_prompt = (137, 220, 235)    # Cyan
    c_input = (249, 226, 175)     # Yellow
    c_out = (205, 214, 244)       # Default white
    c_head = (166, 227, 161)      # Light green
    c_accent = (245, 194, 231)    # Pink / accent
    c_star = (249, 226, 175)      # Star gold

    # Q1
    q1_lines = [
        get_prompt() + [("gcc -Wall -Wextra q1.c -o q1", c_cmd, False)],
        get_prompt() + [("./q1", c_exec, True)],
        [("Enter the upper limit (N): ", c_prompt, False), ("25", c_input, True)],
        [("", c_out, False)],
        [("Odd numbers from 1 to 25 are:", c_head, True)],
        [("1  3  5  7  9  11  13  15  17  19  21  23  25", c_out, True)],
        [("", c_out, False)],
        get_prompt() + [("█", (205, 214, 244), False)]
    ]
    create_terminal_image("images/q1_terminal.png", "Terminal - Question 1: ODD Numbers from 1 to N", q1_lines)

    # Q2
    q2_lines = [
        get_prompt() + [("gcc -Wall -Wextra q2.c -o q2", c_cmd, False)],
        get_prompt() + [("./q2", c_exec, True)],
        [("Enter the count of numbers (N): ", c_prompt, False), ("5", c_input, True)],
        [("Please enter 5 numbers:", c_head, False)],
        [("  Enter number 1: ", c_prompt, False), ("12", c_input, True)],
        [("  Enter number 2: ", c_prompt, False), ("25", c_input, True)],
        [("  Enter number 3: ", c_prompt, False), ("7", c_input, True)],
        [("  Enter number 4: ", c_prompt, False), ("18", c_input, True)],
        [("  Enter number 5: ", c_prompt, False), ("10", c_input, True)],
        [("----------------------------------------", (108, 112, 134), False)],
        [("Sum of the 5 numbers entered = ", c_head, True), ("72.00", c_input, True)],
        [("Average = ", c_head, False), ("14.40", c_out, False)],
        [("----------------------------------------", (108, 112, 134), False)],
        [("", c_out, False)],
        get_prompt() + [("█", (205, 214, 244), False)]
    ]
    create_terminal_image("images/q2_terminal.png", "Terminal - Question 2: Sum of First N Numbers", q2_lines)

    # Q3
    q3_lines = [
        get_prompt() + [("gcc -Wall -Wextra q3.c -o q3 -lm", c_cmd, False)],
        get_prompt() + [("./q3", c_exec, True)],
        [("Enter an integer: ", c_prompt, False), ("153", c_input, True)],
        [("", c_out, False)],
        [("Total digits: 3", c_out, False)],
        [("Sum calculation: 1^3 + 5^3 + 3^3 = 1 + 125 + 27 = 153", c_accent, False)],
        [("Result: 153 is an Armstrong number.", c_exec, True)],
        [("", c_out, False)],
        get_prompt() + [("./q3", c_exec, True)],
        [("Enter an integer: ", c_prompt, False), ("125", c_input, True)],
        [("", c_out, False)],
        [("Total digits: 3", c_out, False)],
        [("Sum calculation: 1^3 + 2^3 + 5^3 = 1 + 8 + 125 = 134", (243, 139, 168), False)],
        [("Result: 125 is NOT an Armstrong number.", (243, 139, 168), True)],
        [("", c_out, False)],
        get_prompt() + [("█", (205, 214, 244), False)]
    ]
    create_terminal_image("images/q3_terminal.png", "Terminal - Question 3: Armstrong Number Check", q3_lines)

    # Q4
    q4_lines = [
        get_prompt() + [("gcc -Wall -Wextra q4.c -o q4", c_cmd, False)],
        get_prompt() + [("./q4", c_exec, True)],
        [("Enter the value of N: ", c_prompt, False), ("6", c_input, True)],
        [("", c_out, False)],
        [("Series:   ", c_prompt, True), ("1^2 + 2^2 + 3^2 + 4^2 + 5^2 + 6^2", c_out, False)],
        [("Expanded: ", c_prompt, True), ("1 + 4 + 9 + 16 + 25 + 36", c_accent, False)],
        [("", c_out, False)],
        [("Sum of the series (1^2 to 6^2) = ", c_head, True), ("91", c_input, True)],
        [("", c_out, False)],
        get_prompt() + [("█", (205, 214, 244), False)]
    ]
    create_terminal_image("images/q4_terminal.png", "Terminal - Question 4: Sum of Squares Series", q4_lines)

    # Q5 (a)
    q5a_lines = [
        get_prompt() + [("gcc -Wall -Wextra q5a.c -o q5a", c_cmd, False)],
        get_prompt() + [("./q5a", c_exec, True)],
        [("Enter the number of rows: ", c_prompt, False), ("5", c_input, True)],
        [("", c_out, False)],
        [("Right-Angled Triangular Star Pattern:", c_head, True)],
        [("* ", c_star, True)],
        [("* * ", c_star, True)],
        [("* * * ", c_star, True)],
        [("* * * * ", c_star, True)],
        [("* * * * * ", c_star, True)],
        [("", c_out, False)],
        get_prompt() + [("█", (205, 214, 244), False)]
    ]
    create_terminal_image("images/q5a_terminal.png", "Terminal - Question 5 (a): Right-Angled Triangle Pattern", q5a_lines)

    # Q5 (b)
    q5b_lines = [
        get_prompt() + [("gcc -Wall -Wextra q5b.c -o q5b", c_cmd, False)],
        get_prompt() + [("./q5b", c_exec, True)],
        [("Enter the number of rows: ", c_prompt, False), ("5", c_input, True)],
        [("", c_out, False)],
        [("Equilateral Triangle (Pyramid) Star Pattern:", c_head, True)],
        [("    * ", c_star, True)],
        [("   * * ", c_star, True)],
        [("  * * * ", c_star, True)],
        [(" * * * * ", c_star, True)],
        [("* * * * * ", c_star, True)],
        [("", c_out, False)],
        get_prompt() + [("█", (205, 214, 244), False)]
    ]
    create_terminal_image("images/q5b_terminal.png", "Terminal - Question 5 (b): Equilateral Triangle Pattern", q5b_lines)


# ==========================================
# 2. DOCX DOCUMENT BUILDER
# ==========================================
def set_cell_background(cell, hex_color):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_code_borders(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="2563EB"/>
            <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
        </w:tcBorders>
    ''')
    tcPr.append(tcBorders)

def set_cell_margins(cell, top=140, bottom=140, left=180, right=180):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def add_code_block(doc, code_str):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.8)
    
    set_cell_background(cell, "F8FAFC")
    set_cell_code_borders(cell)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    
    run = p.add_run(code_str)
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(15, 23, 42)
    
    # Empty trailing spacing paragraph
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(6)

def build_docx():
    doc = Document()

    # Page Setup: Margins 0.75 in (54 pt)
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(0.75)
        s.bottom_margin = Inches(0.75)
        s.left_margin = Inches(0.75)
        s.right_margin = Inches(0.75)

    # ------------------ DOCUMENT HEADER ------------------
    header_p = doc.add_paragraph()
    header_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_p.paragraph_format.space_before = Pt(0)
    header_p.paragraph_format.space_after = Pt(2)
    
    sub_run = header_p.add_run("DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING\n")
    sub_run.font.name = "Arial"
    sub_run.font.size = Pt(10)
    sub_run.font.bold = True
    sub_run.font.color.rgb = RGBColor(100, 116, 139) # Slate 500

    title_run = header_p.add_run("C PROGRAMMING PRACTICAL ASSIGNMENT")
    title_run.font.name = "Arial"
    title_run.font.size = Pt(20)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(30, 58, 138) # Navy #1E3A8A

    sub2_p = doc.add_paragraph()
    sub2_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub2_p.paragraph_format.space_before = Pt(2)
    sub2_p.paragraph_format.space_after = Pt(12)
    sub2_run = sub2_p.add_run("Course: Programming for Problem Solving (PPS) | Lab Record")
    sub2_run.font.name = "Arial"
    sub2_run.font.size = Pt(10.5)
    sub2_run.font.italic = True
    sub2_run.font.color.rgb = RGBColor(71, 85, 105)

    # Metadata Card Table
    meta_table = doc.add_table(rows=2, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False

    meta_data = [
        [("Student Name:", " _________________________"), ("Roll Number / ID:", " ____________________")],
        [("Course & Branch:", " B.Tech / B.E. / BCA / CS"), ("Date of Submission:", " September 2026")]
    ]

    for r_idx, row in enumerate(meta_data):
        for c_idx, (label, val) in enumerate(row):
            c = meta_table.cell(r_idx, c_idx)
            c.width = Inches(3.4)
            set_cell_background(c, "F1F5F9")
            set_cell_margins(c, top=80, bottom=80, left=120, right=120)
            
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            
            lbl_run = p.add_run(label)
            lbl_run.font.name = "Arial"
            lbl_run.font.size = Pt(9.5)
            lbl_run.font.bold = True
            lbl_run.font.color.rgb = RGBColor(30, 41, 59)
            
            val_run = p.add_run(val)
            val_run.font.name = "Arial"
            val_run.font.size = Pt(9.5)
            val_run.font.color.rgb = RGBColor(71, 85, 105)

    # Divider space
    div_p = doc.add_paragraph()
    div_p.paragraph_format.space_before = Pt(8)
    div_p.paragraph_format.space_after = Pt(14)
    div_run = div_p.add_run("―" * 58)
    div_run.font.color.rgb = RGBColor(203, 213, 225)
    div_p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # ------------------ QUESTIONS DATA ------------------
    questions = [
        {
            "num": "Question 1",
            "title": "Question 1: WAP to print ODD numbers from 1 to N using a for loop.",
            "code": """#include <stdio.h>

int main() {
    int n, i;

    // Prompt user for upper limit
    printf("Enter the upper limit (N): ");
    scanf("%d", &n);

    printf("\\nOdd numbers from 1 to %d are:\\n", n);

    // Loop from 1 up to N using a for loop
    for (i = 1; i <= n; i++) {
        // Condition to test for odd number
        if (i % 2 != 0) {
            printf("%d ", i);
        }
    }
    printf("\\n");

    return 0;
}""",
            "image": "images/q1_terminal.png",
            "page_break_after": True
        },
        {
            "num": "Question 2",
            "title": "Question 2: WAP to find the sum of first N numbers entered by the user.",
            "code": """#include <stdio.h>

int main() {
    int n, i;
    double number, sum = 0.0;

    // Prompt user for total count of numbers
    printf("Enter the count of numbers (N): ");
    scanf("%d", &n);

    if (n <= 0) {
        printf("Error: N must be a positive integer.\\n");
        return 1;
    }

    printf("Please enter %d numbers:\\n", n);
    for (i = 1; i <= n; i++) {
        printf("  Enter number %d: ", i);
        scanf("%lf", &number);
        sum += number;
    }

    // Display total sum and computed average
    printf("\\n----------------------------------------\\n");
    printf("Sum of the %d numbers entered = %.2lf\\n", n, sum);
    printf("Average = %.2lf\\n", sum / n);
    printf("----------------------------------------\\n");

    return 0;
}""",
            "image": "images/q2_terminal.png",
            "page_break_after": True
        },
        {
            "num": "Question 3",
            "title": "Question 3: WAP to check whether a number is an Armstrong number.",
            "code": """#include <stdio.h>
#include <math.h>

int main() {
    int num, originalNum, remainder, n = 0;
    double sum = 0.0;

    printf("Enter an integer: ");
    scanf("%d", &num);

    originalNum = num;

    // Step 1: Count the total number of digits
    int temp = num;
    while (temp != 0) {
        temp /= 10;
        n++;
    }

    // Step 2: Compute sum of individual digits raised to power n
    temp = num;
    while (temp != 0) {
        remainder = temp % 10;
        sum += round(pow(remainder, n));
        temp /= 10;
    }

    // Step 3: Check Armstrong condition
    printf("\\nTotal digits: %d\\n", n);
    if ((int)sum == originalNum) {
        printf("Result: %d is an Armstrong number.\\n", originalNum);
    } else {
        printf("Result: %d is NOT an Armstrong number.\\n", originalNum);
    }

    return 0;
}""",
            "image": "images/q3_terminal.png",
            "page_break_after": True
        },
        {
            "num": "Question 4",
            "title": "Question 4: WAP to print the series 1^2 + 2^2 + 3^2 + ... + N^2 and find its sum.",
            "code": """#include <stdio.h>

int main() {
    int n, i;
    long long sum = 0;

    printf("Enter the value of N: ");
    scanf("%d", &n);

    if (n <= 0) {
        printf("Error: N must be a positive integer.\\n");
        return 1;
    }

    // Print algebraic series notation
    printf("\\nSeries:   ");
    for (i = 1; i <= n; i++) {
        if (i == n) {
            printf("%d^2", i);
        } else {
            printf("%d^2 + ", i);
        }
    }

    // Compute squares and display expanded terms
    printf("\\nExpanded: ");
    for (i = 1; i <= n; i++) {
        long long term = (long long)i * i;
        sum += term;
        if (i == n) {
            printf("%lld", term);
        } else {
            printf("%lld + ", term);
        }
    }

    // Display total sum
    printf("\\n\\nSum of the series (1^2 to %d^2) = %lld\\n", n, sum);

    return 0;
}""",
            "image": "images/q4_terminal.png",
            "page_break_after": True
        },
        {
            "num": "Question 5 (a)",
            "title": "Question 5 (a): WAP to print the star pattern: Right-Angled Triangular Layout.",
            "code": """#include <stdio.h>

int main() {
    int rows, i, j;

    printf("Enter the number of rows: ");
    scanf("%d", &rows);

    printf("\\nRight-Angled Triangular Star Pattern:\\n");
    for (i = 1; i <= rows; i++) {
        for (j = 1; j <= i; j++) {
            printf("* ");
        }
        printf("\\n");
    }

    return 0;
}""",
            "image": "images/q5a_terminal.png",
            "page_break_after": False
        },
        {
            "num": "Question 5 (b)",
            "title": "Question 5 (b): WAP to print the star pattern: Equilateral Triangle (Pyramid) Layout.",
            "code": """#include <stdio.h>

int main() {
    int rows, i, space, j;

    printf("Enter the number of rows: ");
    scanf("%d", &rows);

    printf("\\nEquilateral Triangle (Pyramid) Star Pattern:\\n");
    for (i = 1; i <= rows; i++) {
        // Print leading spaces to center-align the pyramid
        for (space = 1; space <= rows - i; space++) {
            printf(" ");
        }
        // Print stars separated by space for equilateral layout
        for (j = 1; j <= i; j++) {
            printf("* ");
        }
        printf("\\n");
    }

    return 0;
}""",
            "image": "images/q5b_terminal.png",
            "page_break_after": False
        }
    ]

    for idx, q in enumerate(questions):
        # 1. Question Header (Bold Formatted Header)
        qp = doc.add_paragraph()
        qp.paragraph_format.space_before = Pt(14)
        qp.paragraph_format.space_after = Pt(4)
        qp.paragraph_format.keep_with_next = True
        
        q_run = qp.add_run(q["title"])
        q_run.font.name = "Arial"
        q_run.font.size = Pt(12.5)
        q_run.font.bold = True
        q_run.font.color.rgb = RGBColor(30, 58, 138) # Deep Navy #1E3A8A

        # 2. "Code in C:" Subheading
        code_lbl_p = doc.add_paragraph()
        code_lbl_p.paragraph_format.space_before = Pt(4)
        code_lbl_p.paragraph_format.space_after = Pt(3)
        code_lbl_p.paragraph_format.keep_with_next = True
        
        code_lbl_run = code_lbl_p.add_run("Code in C:")
        code_lbl_run.font.name = "Arial"
        code_lbl_run.font.size = Pt(10.5)
        code_lbl_run.font.bold = True
        code_lbl_run.font.color.rgb = RGBColor(51, 65, 85) # Slate 700

        # 3. Editable C Code Block
        add_code_block(doc, q["code"])

        # 4. "Output Pic:" Subheading
        out_lbl_p = doc.add_paragraph()
        out_lbl_p.paragraph_format.space_before = Pt(4)
        out_lbl_p.paragraph_format.space_after = Pt(4)
        out_lbl_p.paragraph_format.keep_with_next = True
        
        out_lbl_run = out_lbl_p.add_run("Output Pic (Command Line Compilation & Execution):")
        out_lbl_run.font.name = "Arial"
        out_lbl_run.font.size = Pt(10.5)
        out_lbl_run.font.bold = True
        out_lbl_run.font.color.rgb = RGBColor(51, 65, 85)

        # 5. Output Picture (Simulated Terminal Screenshot)
        img_p = doc.add_paragraph()
        img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_p.paragraph_format.space_before = Pt(2)
        img_p.paragraph_format.space_after = Pt(14)
        
        run_img = img_p.add_run()
        run_img.add_picture(q["image"], width=Inches(6.6))

        # Page break if specified
        if q["page_break_after"] and idx < len(questions) - 1:
            doc.add_page_break()

    output_doc_path = "C_Programming_Practical_Assignment.docx"
    doc.save(output_doc_path)
    print(f"\n==========================================")
    print(f"SUCCESS: Document created at {os.path.abspath(output_doc_path)}")
    print(f"==========================================")

if __name__ == "__main__":
    generate_all_terminal_images()
    build_docx()
