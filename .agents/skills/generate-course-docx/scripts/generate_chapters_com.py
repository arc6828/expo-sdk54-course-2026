import glob
import os
import re
import sys
import win32com.client
from common_docx import (
    FORM_DIR,
    OUT_DIR,
    ROOT_DIR,
    WD_ALIGN_CENTER,
    WD_ALIGN_LEFT,
    WD_ALIGN_THAI_JUSTIFY,
    WD_FORMAT_DOCX,
    WD_THAI,
    WD_YELLOW,
    clean_thai_prose_segment,
    collapse_empty_paragraphs,
    configure_section_book_layout,
    ensure_normal_style_sarabun,
)

sys.stdout.reconfigure(encoding="utf-8")
os.makedirs(OUT_DIR, exist_ok=True)
ch_dirs = sorted(glob.glob(os.path.join(ROOT_DIR, "course", "chapter-*")))

roman_map = {
    1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII",
    8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII", 13: "XIII",
}

chapter_titles = {
    1: "ความรู้เบื้องต้นเกี่ยวกับ React Native Expo และการเตรียมสภาพแวดล้อม",
    2: "การจัดเลย์เอาต์หน้าจอด้วย Flexbox",
    3: "คอมโพเนนต์พื้นฐานและการจัดการปฏิสัมพันธ์กับผู้ใช้",
    4: "การจัดการสถานะ พร็อพส์ และแบบฟอร์มรับข้อมูล",
    5: "การแสดงผลรายการข้อมูลและประสิทธิภาพการทำงาน",
    6: "ระบบนำทางและสถาปัตยกรรมการเปลี่ยนหน้าจอด้วย Expo Router",
    7: "การตกแต่งอินเทอร์เฟซ ไอคอน และรูปภาพประสิทธิภาพสูง",
    8: "การเก็บข้อมูลในเครื่องและการเชื่อมต่อเครือข่าย API",
    9: "พิกัดตำแหน่ง แผนที่ และเซนเซอร์อุปกรณ์",
    10: "การใช้งานคลาวด์ดาต้าเบสด้วย Supabase",
    11: "การใช้งานกล้อง อัลบั้มภาพ และระบบจัดเก็บไฟล์เนทีฟร่วมกับคลาวด์",
    12: "ระบบยืนยันตัวตนและการเข้าถึงข้อมูลด้วย Supabase Authentication",
    13: "การดีบั๊ก การสร้างแอปพลิเคชัน และการเผยแพร่ด้วย EAS Build",
}

table_captions = {
    1: "การเปรียบเทียบแนวทางการพัฒนาแอปพลิเคชันด้วย React Native และ Expo",
    2: "ค่าคงที่และทิศทางการจัดวางของ flexDirection",
    3: "การเปรียบเทียบคุณสมบัติระหว่าง View และ ScrollView",
    4: "การเปรียบเทียบคุณลักษณะระหว่าง State และ Props",
    11: "สรุปเปรียบเทียบระบบจัดเก็บไฟล์ทั้ง 3 รูปแบบ",
}


def generate_chapter_docx(word, ch_num):
    ch_dir = ch_dirs[ch_num - 1]
    file_num = 7 + ch_num * 2
    roman = roman_map[ch_num]
    src_name = f"{file_num:02d}-Chater-{roman}.doc"
    dst_name = f"{file_num:02d}-Chater-{roman}.docx"
    src_path = os.path.join(FORM_DIR, src_name)
    dst_path = os.path.join(OUT_DIR, dst_name)

    doc = word.Documents.Open(src_path, ReadOnly=True)
    ensure_normal_style_sarabun(doc)

    # Clear template body down to 1 working paragraph so all styles are explicit on 'Normal'
    doc.Content.Text = ""

    def write_para(
        text,
        font_size=16,
        bold=False,
        align=WD_ALIGN_THAI_JUSTIFY,
        first_indent_pt=42.55,
        left_indent_pt=0,
        space_before_pt=0,
        space_after_pt=0,
        yellow=True,
        keep_with_next=False,
        page_break_before=False,
        allow_inline_bold=True,
        sanitize_prose=True,
    ):
        p = doc.Paragraphs(doc.Paragraphs.Count)
        p.Style = doc.Styles("Normal")
        p.Alignment = align
        p.LeftIndent = left_indent_pt
        p.RightIndent = 0
        p.FirstLineIndent = first_indent_pt
        p.SpaceBefore = space_before_pt
        p.SpaceAfter = space_after_pt
        p.LineSpacingRule = 0
        p.KeepWithNext = -1 if keep_with_next else 0
        p.PageBreakBefore = -1 if page_break_before else 0

        rng = p.Range
        rng.End = rng.End - 1

        if not text:
            rng.Text = ""
            rng.Font.Name = "TH SarabunPSK"
            rng.Font.NameBi = "TH SarabunPSK"
            rng.Font.NameOther = "TH SarabunPSK"
            rng.Font.Size = font_size
            rng.Font.SizeBi = font_size
            rng.HighlightColorIndex = 0
            doc.Paragraphs.Add()
            return

        text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
        if not allow_inline_bold:
            text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)

        # Strip bold immediately before ':' if any slipped in
        text = re.sub(r"\*\*([^*:]+):\*\*", r"\1 ", text)
        text = re.sub(r"\*\*([^*:]+)\*\*:", r"\1 ", text)

        pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")
        segments = []
        pos = 0
        for m in pattern.finditer(text):
            if m.start() > pos:
                raw_seg = text[pos : m.start()]
                if sanitize_prose:
                    raw_seg = clean_thai_prose_segment(raw_seg)
                segments.append(("plain", raw_seg))
            tok = m.group(0)
            if tok.startswith("**") and tok.endswith("**"):
                inner = tok[2:-2]
                if sanitize_prose:
                    inner = clean_thai_prose_segment(inner)
                segments.append(("bold" if allow_inline_bold else "plain", inner))
            elif tok.startswith("`") and tok.endswith("`"):
                segments.append(("code", tok[1:-1]))
            elif tok.startswith("*") and tok.endswith("*"):
                inner = tok[1:-1]
                if sanitize_prose:
                    inner = clean_thai_prose_segment(inner)
                segments.append(("italic", inner))
            pos = m.end()
        if pos < len(text):
            raw_seg = text[pos:]
            if sanitize_prose:
                raw_seg = clean_thai_prose_segment(raw_seg)
            segments.append(("plain", raw_seg))

        full_plain = "".join(s[1] for s in segments)
        rng.Text = full_plain
        rng.Font.Name = "TH SarabunPSK"
        rng.Font.NameBi = "TH SarabunPSK"
        rng.Font.NameOther = "TH SarabunPSK"
        rng.Font.Size = font_size
        rng.Font.SizeBi = font_size
        rng.Font.Bold = -1 if bold else 0
        rng.Font.BoldBi = -1 if bold else 0
        rng.Font.Italic = 0
        rng.Font.ItalicBi = 0
        rng.HighlightColorIndex = WD_YELLOW if yellow else 0
        rng.LanguageID = WD_THAI
        rng.LanguageIDOther = WD_THAI

        p_start = p.Range.Start
        offset = 0
        for stype, stxt in segments:
            slen = len(stxt)
            if stype != "plain" and slen > 0:
                srng = doc.Range(p_start + offset, p_start + offset + slen)
                if stype == "bold":
                    srng.Font.Bold = -1
                    srng.Font.BoldBi = -1
                elif stype == "italic":
                    srng.Font.Italic = -1
                    srng.Font.ItalicBi = -1
                elif stype == "code":
                    srng.Font.Name = "Consolas"
                    srng.Font.NameOther = "Consolas"
                    srng.Font.Size = 10.5 if font_size == 16 else max(10.0, font_size - 5)
            offset += slen

        doc.Paragraphs.Add()

    def write_code_box(code_lines):
        p = doc.Paragraphs(doc.Paragraphs.Count)
        p.Style = doc.Styles("Normal")
        p.Alignment = WD_ALIGN_LEFT
        p.FirstLineIndent = 0
        p.LeftIndent = 14
        p.SpaceBefore = 4
        p.SpaceAfter = 4
        p.KeepWithNext = 0
        p.PageBreakBefore = 0
        rng = p.Range
        rng.End = rng.End - 1
        tbl = doc.Tables.Add(rng, 1, 1)
        tbl.Borders.Enable = True
        cell = tbl.Cell(1, 1)
        cell.Shading.BackgroundPatternColor = 0xFAF8F5
        c_rng = cell.Range
        c_rng.End = c_rng.End - 1
        c_rng.Text = "\r".join(code_lines)
        c_rng.Font.Name = "Consolas"
        c_rng.Font.NameOther = "Consolas"
        c_rng.Font.NameBi = "TH SarabunPSK"
        c_rng.Font.Size = 10
        c_rng.Font.SizeBi = 12
        c_rng.Font.Bold = 0
        c_rng.Font.BoldBi = 0
        c_rng.HighlightColorIndex = WD_YELLOW
        c_rng.LanguageID = WD_THAI
        c_rng.LanguageIDOther = WD_THAI
        for cp in cell.Range.Paragraphs:
            cp.Alignment = WD_ALIGN_LEFT
            cp.FirstLineIndent = 0
            cp.LeftIndent = 4
            cp.SpaceBefore = 0
            cp.SpaceAfter = 0
        doc.Paragraphs.Add()

    def write_md_table(rows_data):
        p = doc.Paragraphs(doc.Paragraphs.Count)
        p.Style = doc.Styles("Normal")
        p.Alignment = WD_ALIGN_LEFT
        p.FirstLineIndent = 0
        p.LeftIndent = 0
        p.KeepWithNext = 0
        p.PageBreakBefore = 0
        rng = p.Range
        rng.End = rng.End - 1
        num_rows = len(rows_data)
        num_cols = len(rows_data[0])
        tbl = doc.Tables.Add(rng, num_rows, num_cols)
        tbl.Borders.Enable = True
        for r_i, r_cells in enumerate(rows_data, start=1):
            is_hdr = r_i == 1
            for c_i, c_txt in enumerate(r_cells, start=1):
                cell = tbl.Cell(r_i, c_i)
                if is_hdr:
                    cell.Shading.BackgroundPatternColor = 0xEDE8E2
                cr = cell.Range
                cr.End = cr.End - 1
                clean_txt = re.sub(r"\*\*([^*]+)\*\*", r"\1", c_txt.strip())
                clean_txt = clean_txt.replace("`", "")
                clean_txt = clean_thai_prose_segment(clean_txt)
                cr.Text = clean_txt
                cr.Font.Name = "TH SarabunPSK"
                cr.Font.NameBi = "TH SarabunPSK"
                cr.Font.NameOther = "TH SarabunPSK"
                cr.Font.Size = 16
                cr.Font.SizeBi = 16
                cr.Font.Bold = -1 if (is_hdr or ("**" in c_txt)) else 0
                cr.Font.BoldBi = -1 if (is_hdr or ("**" in c_txt)) else 0
                cr.HighlightColorIndex = WD_YELLOW
                cr.LanguageID = WD_THAI
                cr.LanguageIDOther = WD_THAI
                cell.Range.Paragraphs(1).Alignment = WD_ALIGN_CENTER if is_hdr else WD_ALIGN_LEFT
                cell.Range.Paragraphs(1).FirstLineIndent = 0
                cell.Range.Paragraphs(1).LeftIndent = 0
        doc.Paragraphs.Add()

    def render_md_lines(lines, is_quiz=False, is_lab=False):
        i = 0
        n = len(lines)
        is_ref = False
        quiz_num = 0

        while i < n:
            line = lines[i].rstrip("\r\n")
            stripped = line.strip()

            if (
                not stripped
                or stripped == "---"
                or stripped.startswith("← [")
                or stripped.startswith("[กลับหน้า")
            ):
                i += 1
                continue

            # Stop before Quiz answers/explanations
            if is_quiz and stripped.startswith("## ") and "เฉลย" in stripped:
                break

            # Stop before Lab Complete Solution (and any bonus code after it)
            if is_lab and stripped.startswith("## ") and (
                re.match(r"^##\s*4[\.\)]", stripped)
                or "โค้ดเฉลยฉบับสมบูรณ์" in stripped
                or "Complete Solution" in stripped
            ):
                break

            # Code blocks
            if stripped.startswith("```"):
                code_lines = []
                i += 1
                while i < n and not lines[i].strip().startswith("```"):
                    code_lines.append(lines[i].rstrip("\r\n"))
                    i += 1
                i += 1
                write_code_box(code_lines)
                continue

            # Markdown tables
            if stripped.startswith("|") and stripped.endswith("|"):
                table_rows = []
                while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                    row_str = lines[i].strip()[1:-1]
                    cells = [c.strip() for c in row_str.split("|")]
                    if not all(re.match(r"^:?-+:?$", c) for c in cells):
                        table_rows.append(cells)
                    i += 1
                if table_rows:
                    cap_txt = table_captions.get(ch_num, f"ข้อมูลเปรียบเทียบประจำบทที่ {ch_num}")
                    write_para(
                        f"**ตารางที่ {ch_num}.1** {cap_txt}",
                        font_size=16,
                        bold=False,
                        align=WD_ALIGN_LEFT,
                        first_indent_pt=0,
                        space_before_pt=6,
                        space_after_pt=2,
                        keep_with_next=True,
                    )
                    write_md_table(table_rows)
                continue

            # Blockquotes -> render cleanly as standard academic paragraph (no bold-before-':', no ':')
            if stripped.startswith(">"):
                bq_lines = []
                while i < n and lines[i].strip().startswith(">"):
                    bql = re.sub(r"^>\s*", "", lines[i].strip())
                    if re.match(r"^\[!(NOTE|IMPORTANT|TIP|WARNING|CAUTION)\]", bql):
                        i += 1
                        continue
                    if bql:
                        bq_lines.append(bql)
                    i += 1
                if bq_lines:
                    write_para(
                        " ".join(bq_lines),
                        font_size=16,
                        bold=False,
                        align=WD_ALIGN_THAI_JUSTIFY,
                        first_indent_pt=42.55,
                    )
                continue

            # H1 headings in Quiz / Lab
            if stripped.startswith("# "):
                if is_quiz:
                    # Page break right before แบบฝึกหัด (18pt Bold Flush-Left)
                    write_para(
                        "แบบฝึกหัด",
                        font_size=18,
                        bold=True,
                        align=WD_ALIGN_LEFT,
                        first_indent_pt=0,
                        space_before_pt=0,
                        space_after_pt=4,
                        keep_with_next=True,
                        page_break_before=True,
                    )
                elif is_lab:
                    lab_title = re.sub(r"^#\s*ปฏิบัติการ\s*บทที่\s*\d+\s*[:\s]*", "", stripped)
                    lab_title = re.sub(r"^เรื่อง\s*", "", lab_title)
                    lab_title = re.sub(r"\s*\(Lab\)\s*$", "", lab_title).strip()
                    write_para(
                        f"ปฏิบัติการท้ายบทเรียน เรื่อง {lab_title}",
                        font_size=16,
                        bold=True,
                        align=WD_ALIGN_LEFT,
                        first_indent_pt=0,
                        space_before_pt=10,
                        space_after_pt=4,
                        keep_with_next=True,
                    )
                i += 1
                continue

            # H2 headings
            if stripped.startswith("## "):
                h2_txt = stripped[3:].strip()
                is_ref = False
                if is_quiz:
                    if "คำถามประจำบทเรียน" in h2_txt:
                        write_para(
                            "คำถามประจำบทเรียน (10 ข้อ)",
                            font_size=16,
                            bold=True,
                            align=WD_ALIGN_LEFT,
                            first_indent_pt=0,
                            space_before_pt=4,
                            space_after_pt=2,
                            keep_with_next=True,
                        )
                    i += 1
                    continue
                if is_lab:
                    # Convert e.g. '1. วัตถุประสงค์' -> '1) วัตถุประสงค์'
                    h2_txt = re.sub(r"^(\d+)\.\s+", r"\1) ", h2_txt)
                    write_para(
                        h2_txt,
                        font_size=16,
                        bold=True,
                        align=WD_ALIGN_LEFT,
                        first_indent_pt=42.55,
                        space_before_pt=6,
                        space_after_pt=2,
                        keep_with_next=True,
                    )
                    i += 1
                    continue

                if "สรุปท้ายบทเรียน" in h2_txt or h2_txt == "สรุป":
                    h2_txt = "สรุป"
                elif "แหล่งข้อมูลอ้างอิง" in h2_txt:
                    h2_txt = "เอกสารอ้างอิง"
                    is_ref = True
                elif ch_num == 11 and "สรุปเปรียบเทียบระบบจัดเก็บไฟล์" in h2_txt:
                    write_para(
                        h2_txt,
                        font_size=16,
                        bold=True,
                        align=WD_ALIGN_LEFT,
                        first_indent_pt=42.55,
                        space_before_pt=4,
                        keep_with_next=True,
                    )
                    i += 1
                    continue
                elif "[เนื้อหาพิเศษตอนท้าย" in h2_txt:
                    h2_txt = re.sub(r"^\[เนื้อหาพิเศษตอนท้าย[^\]]*\]\s*:?\s*", "", h2_txt)

                # TOC-level headings: 18pt Bold, Flush Left (no indent), uniform TH SarabunPSK
                h2_txt = h2_txt.replace("`", "")
                write_para(
                    h2_txt,
                    font_size=18,
                    bold=True,
                    align=WD_ALIGN_LEFT,
                    first_indent_pt=0,
                    left_indent_pt=0,
                    space_before_pt=8,
                    space_after_pt=3,
                    keep_with_next=True,
                )
                i += 1
                continue

            # H3 headings
            if stripped.startswith("### "):
                h3_txt = stripped[4:].strip()
                if is_quiz:
                    # Quiz question: NO bold, NO indent, NO ':', NO '?'
                    quiz_num += 1
                    q_body = re.sub(r"^(?:ข้อ(?:ที่)?\s*\d+\s*[:\.\)]?\s*|\d+[\.\)]\s*)", "", h3_txt).strip()
                    write_para(
                        f"{quiz_num}) {q_body}",
                        font_size=16,
                        bold=False,
                        align=WD_ALIGN_THAI_JUSTIFY,
                        first_indent_pt=0,
                        left_indent_pt=0,
                        space_before_pt=4,
                        space_after_pt=1,
                        keep_with_next=True,
                        allow_inline_bold=False,
                    )
                    i += 1
                    continue

                h3_txt = re.sub(r"^(\d+\.\d+)\.?\s+", r"\1) ", h3_txt)
                h3_txt = re.sub(r"^(\d+)\.\s+", r"\1) ", h3_txt)
                write_para(
                    h3_txt,
                    font_size=16,
                    bold=True,
                    align=WD_ALIGN_LEFT,
                    first_indent_pt=42.55,
                    space_before_pt=4,
                    space_after_pt=1,
                    keep_with_next=True,
                )
                i += 1
                continue

            # H4 headings
            if stripped.startswith("#### "):
                h4_txt = stripped[5:].strip()
                h4_txt = re.sub(r"^(\d+\.\d+)\.?\s+", r"\1) ", h4_txt)
                h4_txt = re.sub(r"^(\d+)\.\s+", r"\1) ", h4_txt)
                write_para(
                    h4_txt,
                    font_size=16,
                    bold=True,
                    align=WD_ALIGN_LEFT,
                    first_indent_pt=42.55,
                    space_before_pt=3,
                    keep_with_next=True,
                )
                i += 1
                continue

            # APA References (hanging indent, preserve URLs/colons verbatim)
            if is_ref and (stripped.startswith("* ") or stripped.startswith("- ")):
                ref_txt = stripped[2:].strip()
                write_para(
                    ref_txt,
                    font_size=16,
                    bold=False,
                    align=WD_ALIGN_LEFT,
                    first_indent_pt=-36,
                    left_indent_pt=36,
                    sanitize_prose=False,
                )
                i += 1
                continue

            # Safety fallback if any bullet line remained outside references -> render as prose without bullet
            m_bul = re.match(r"^(\s*)([*-])\s+(.*)$", line)
            if m_bul:
                bul_txt = m_bul.group(3).strip()
                write_para(
                    bul_txt,
                    font_size=16,
                    bold=False,
                    align=WD_ALIGN_THAI_JUSTIFY,
                    first_indent_pt=42.55,
                )
                i += 1
                continue

            # Sub-numbered items: 1.1) or 1.1. or 1.1
            m_subnum = re.match(r"^(\s*)(\d+\.\d+)[\.\)]?\s+(.*)$", line)
            if m_subnum and not is_quiz:
                sub_prefix = f"{m_subnum.group(2)}) "
                sub_txt = m_subnum.group(3).strip()
                write_para(
                    sub_prefix + sub_txt,
                    font_size=16,
                    bold=False,
                    align=WD_ALIGN_THAI_JUSTIFY,
                    first_indent_pt=56.7,
                )
                i += 1
                continue

            # Top-level numbered items: 1) or 1.
            m_num = re.match(r"^(\s*)(\d+)[\.\)]\s+(.*)$", line)
            if m_num:
                if is_quiz:
                    quiz_num += 1
                    write_para(
                        f"{m_num.group(2)}) {m_num.group(3).strip()}",
                        font_size=16,
                        bold=False,
                        align=WD_ALIGN_THAI_JUSTIFY,
                        first_indent_pt=0,
                        left_indent_pt=0,
                        space_before_pt=4,
                        keep_with_next=True,
                        allow_inline_bold=False,
                    )
                else:
                    num_prefix = f"{m_num.group(2)}) "
                    num_txt = m_num.group(3).strip()
                    write_para(
                        num_prefix + num_txt,
                        font_size=16,
                        bold=False,
                        align=WD_ALIGN_THAI_JUSTIFY,
                        first_indent_pt=42.55,
                    )
                i += 1
                continue

            # Quiz choices ก. ข. ค. ง. -> indented 28.35 pt (1 cm), unbolded, single line
            m_opt = re.match(r"^([กขคง]\.)\s+(.*)$", stripped)
            if m_opt:
                write_para(
                    f"{m_opt.group(1)} {m_opt.group(2).strip()}",
                    font_size=16,
                    bold=False,
                    align=WD_ALIGN_LEFT,
                    first_indent_pt=28.35,
                    left_indent_pt=0,
                    allow_inline_bold=False,
                )
                i += 1
                continue

            write_para(
                stripped,
                font_size=16,
                bold=False,
                align=WD_ALIGN_THAI_JUSTIFY,
                first_indent_pt=42.55,
            )
            i += 1

    # 1. Chapter Number & Chapter Title: identical font (TH SarabunPSK 20pt Bold + Center)
    write_para(
        f"บทที่ {ch_num}",
        font_size=20,
        bold=True,
        align=WD_ALIGN_CENTER,
        first_indent_pt=0,
        space_before_pt=0,
        space_after_pt=0,
        yellow=(ch_num > 10),
        keep_with_next=True,
    )
    write_para(
        chapter_titles[ch_num],
        font_size=20,
        bold=True,
        align=WD_ALIGN_CENTER,
        first_indent_pt=0,
        space_before_pt=0,
        space_after_pt=8,
        yellow=True,
        keep_with_next=True,
    )

    # 2. Read 02-content.md and guarantee strictly 1 overview paragraph before X.1
    with open(os.path.join(ch_dir, "02-content.md"), "r", encoding="utf-8") as f:
        content_lines = f.readlines()

    first_h2_idx = 0
    intro_parts = []
    for idx, l in enumerate(content_lines):
        s = l.strip()
        if s.startswith("## "):
            first_h2_idx = idx
            break
        if s and not s.startswith("# ") and s != "---" and not s.startswith("← ["):
            intro_parts.append(s)

    if intro_parts:
        overview_text = " ".join(intro_parts)
        write_para(
            overview_text,
            font_size=16,
            bold=False,
            align=WD_ALIGN_THAI_JUSTIFY,
            first_indent_pt=42.55,
            space_after_pt=4,
            allow_inline_bold=False,
        )

    body_after_intro = content_lines[first_h2_idx:]

    ref_start_idx = None
    for idx, l in enumerate(body_after_intro):
        if "แหล่งข้อมูลอ้างอิง" in l and l.startswith("## "):
            ref_start_idx = idx
            break

    main_content_lines = body_after_intro[:ref_start_idx] if ref_start_idx is not None else body_after_intro
    ref_content_lines = body_after_intro[ref_start_idx:] if ref_start_idx is not None else []

    render_md_lines(main_content_lines)

    # 3. Quiz (with Page Break before แบบฝึกหัดท้ายบทเรียน, no bold/indent on questions, no answers)
    with open(os.path.join(ch_dir, "03-quiz.md"), "r", encoding="utf-8") as f:
        quiz_lines = f.readlines()
    render_md_lines(quiz_lines, is_quiz=True)

    # 4. Lab (without Complete Solution)
    with open(os.path.join(ch_dir, "04-lab.md"), "r", encoding="utf-8") as f:
        lab_lines = f.readlines()
    render_md_lines(lab_lines, is_lab=True)

    # 5. End-of-chapter References
    if ref_content_lines:
        render_md_lines(ref_content_lines)

    # Collapse any duplicate empty paragraphs and remove trailing empty line
    collapse_empty_paragraphs(doc)

    # Configure duplex book margins & odd/even headers
    configure_section_book_layout(doc.Sections(1), mode="main")

    doc.Content.LanguageID = WD_THAI
    doc.Content.LanguageIDOther = WD_THAI

    doc.Repaginate()
    pages = doc.ComputeStatistics(2)

    # Verify all quiz choices fit on 1 line
    wrapped_opts = []
    for pi in range(1, doc.Paragraphs.Count + 1):
        p = doc.Paragraphs(pi)
        if p.Range.Information(12):
            continue
        t = p.Range.Text.strip()
        if re.match(r"^[กขคง]\.\s+", t):
            r = p.Range
            r.End -= 1
            s_ln = doc.Range(r.Start, r.Start + 1).Information(10)
            e_ln = doc.Range(r.End - 1, r.End).Information(10)
            if e_ln != s_ln:
                wrapped_opts.append(t)

    doc.SaveAs2(dst_path, FileFormat=WD_FORMAT_DOCX)
    doc.Close(0)
    print(f"Generated {dst_name} (Pages={pages}, WrappedQuizOpts={len(wrapped_opts)})")
    for wo in wrapped_opts:
        print(f"  [WARN WRAPPED CHOICE Ch{ch_num:02d}]: {wo}")
    return pages


if __name__ == "__main__":
    start_ch = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    end_ch = int(sys.argv[2]) if len(sys.argv) > 2 else 13
    word = win32com.client.Dispatch("Word.Application")
    try:
        word.Visible = False
        word.DisplayAlerts = 0
        word.ScreenUpdating = False
    except Exception:
        pass
    try:
        for ch in range(start_ch, end_ch + 1):
            generate_chapter_docx(word, ch)
    finally:
        word.Quit()
