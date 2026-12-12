import glob
import os
import re
import sys
import win32com.client
from common_docx import (
    FORM_DIR,
    OUT_DIR,
    ROOT_DIR,
    WD_ALIGN_THAI_JUSTIFY,
    WD_FORMAT_DOCX,
    WD_THAI,
    WD_YELLOW,
    clean_thai_prose_segment,
    collapse_empty_paragraphs,
    configure_section_book_layout,
)

sys.stdout.reconfigure(encoding="utf-8")
os.makedirs(OUT_DIR, exist_ok=True)
ch_dirs = sorted(glob.glob(os.path.join(ROOT_DIR, "course", "chapter-*")))

roman_map = {
    1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII",
    8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII", 13: "XIII",
}


def strip_md_inline_no_colon(s):
    s = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = s.replace("`", "")
    s = clean_thai_prose_segment(s)
    return s.strip()


def parse_lesson_plan(ch_dir):
    lp_file = os.path.join(ch_dir, "01-lesson-plan.md")
    ct_file = os.path.join(ch_dir, "02-content.md")

    # Topics from H2 headings of 02-content.md so they match the chapter numbering and TOC
    topics = []
    with open(ct_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("## "):
                t = line[3:].strip()
                if "สรุปท้ายบทเรียน" in t or "แหล่งข้อมูลอ้างอิง" in t:
                    continue
                if "สรุปเปรียบเทียบระบบจัดเก็บไฟล์" in t:
                    continue
                if "[เนื้อหาพิเศษตอนท้าย (Bonus Section)]" in t:
                    t = re.sub(r"^\[เนื้อหาพิเศษตอนท้าย[^\]]*\]\s*:?\s*", "", t)
                topics.append(strip_md_inline_no_colon(t))

    objectives = []
    methods = []
    materials = []
    measurements = []
    evaluations = []

    curr = None
    with open(lp_file, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("## ") or s.startswith("### "):
                if "วัตถุประสงค์เชิงพฤติกรรม" in s:
                    curr = "obj"
                elif "วิธีสอนและกิจกรรม" in s:
                    curr = "met"
                elif "สื่อการเรียนการสอน" in s:
                    curr = "mat"
                elif "การวัดผล" in s and "การประเมินผล" not in s:
                    curr = "mea"
                elif "การประเมินผล" in s and "การวัดผล" not in s:
                    curr = "eva"
                else:
                    curr = None
                continue
            if not curr or not s or s == "---" or s.startswith("["):
                continue
            m = re.match(r"^(\d+(?:\.\d+)?[\.\)]?)\s+(.*)$", s)
            if not m:
                continue
            body_txt = strip_md_inline_no_colon(m.group(2).strip())
            if curr == "obj":
                objectives.append(body_txt)
            elif curr == "met":
                # Explicitly NO bold prefix and NO ':' in Thai narration per comments.md
                methods.append(body_txt)
            elif curr == "mat":
                materials.append(body_txt)
            elif curr == "mea":
                measurements.append(body_txt)
            elif curr == "eva":
                evaluations.append(body_txt)

    return topics, objectives, methods, materials, measurements, evaluations


def set_cell_text(tbl, row_idx, text, prefix="", align_thai=False, first_indent_pt=45.0):
    cell = tbl.Cell(row_idx, 1)
    try:
        cell.Range.ListFormat.RemoveNumbers()
    except Exception:
        pass
    rng = cell.Range
    rng.End = rng.End - 1
    rng.Text = prefix + text

    p1 = cell.Range.Paragraphs(1)
    p1.LeftIndent = 0
    p1.RightIndent = 0
    if first_indent_pt is not None:
        p1.FirstLineIndent = first_indent_pt

    full_rng = cell.Range
    full_rng.End = full_rng.End - 1
    full_rng.Font.Name = "TH SarabunPSK"
    full_rng.Font.NameBi = "TH SarabunPSK"
    full_rng.Font.NameOther = "TH SarabunPSK"
    full_rng.Font.Size = 16
    full_rng.Font.SizeBi = 16
    full_rng.Font.Bold = 0
    full_rng.Font.BoldBi = 0
    full_rng.LanguageID = WD_THAI
    full_rng.LanguageIDOther = WD_THAI

    if prefix:
        pref_rng = cell.Range
        pref_rng.End = pref_rng.Start + len(prefix)
        pref_rng.HighlightColorIndex = 0

    fill_rng = cell.Range
    fill_rng.Start = fill_rng.Start + len(prefix)
    fill_rng.End = fill_rng.End - 1
    fill_rng.HighlightColorIndex = WD_YELLOW

    if align_thai:
        p1.Alignment = WD_ALIGN_THAI_JUSTIFY


word = win32com.client.Dispatch("Word.Application")
try:
    word.Visible = False
    word.DisplayAlerts = 0
except Exception:
    pass

try:
    for ch_num in range(1, 14):
        ch_dir = ch_dirs[ch_num - 1]
        topics, objectives, methods, materials, measurements, evaluations = parse_lesson_plan(ch_dir)

        file_num = 6 + ch_num * 2
        roman = roman_map[ch_num]
        src_name = f"{file_num:02d}-Plan-{roman}.doc"
        dst_name = f"{file_num:02d}-Plan-{roman}.docx"
        src_path = os.path.join(FORM_DIR, src_name)
        dst_path = os.path.join(OUT_DIR, dst_name)

        doc = word.Documents.Open(src_path, ReadOnly=True)

        # Ensure title paragraph is explicitly Normal + 20pt Bold Center so InsertFile never alters it
        p1 = doc.Paragraphs(1)
        p1_rng = p1.Range
        p1_rng.End -= 1
        p1_rng.Text = f"แผนบริหารการสอนประจำบทที่ {ch_num}"
        p1.Style = doc.Styles("Normal")
        p1.Alignment = 1  # Center
        p1.FirstLineIndent = 0
        p1.LeftIndent = 0
        p1_rng.Font.Name = "TH SarabunPSK"
        p1_rng.Font.NameBi = "TH SarabunPSK"
        p1_rng.Font.NameOther = "TH SarabunPSK"
        p1_rng.Font.Size = 20
        p1_rng.Font.SizeBi = 20
        p1_rng.Font.Bold = -1
        p1_rng.Font.BoldBi = -1
        p1_rng.HighlightColorIndex = 0
        if ch_num > 10:
            num_rng = doc.Range(p1_rng.End - len(str(ch_num)), p1_rng.End)
            num_rng.HighlightColorIndex = WD_YELLOW

        tbl1 = doc.Tables(1)
        tbl2 = doc.Tables(2)

        # --- TABLE 1 (work bottom-to-top) ---
        # 4. สื่อการเรียนการสอน: template has 7 rows (23..29)
        diff_mat = len(materials) - 7
        if diff_mat < 0:
            for r in range(29, 29 + diff_mat, -1):
                tbl1.Rows(r).Delete()
        elif diff_mat > 0:
            for _ in range(diff_mat):
                tbl1.Rows.Add(tbl1.Rows(29))
        for i, m_txt in enumerate(materials):
            set_cell_text(tbl1, 23 + i, m_txt, prefix=f"{i+1}) ", align_thai=True)

        # 3. วิธีสอนและกิจกรรมการเรียนการสอนประจำบท: template has 5 rows (16..20)
        diff_met = len(methods) - 5
        if diff_met < 0:
            for r in range(20, 20 + diff_met, -1):
                tbl1.Rows(r).Delete()
        elif diff_met > 0:
            for _ in range(diff_met):
                tbl1.Rows.Add(tbl1.Rows(20))
        for i, m_txt in enumerate(methods):
            set_cell_text(tbl1, 16 + i, m_txt, prefix=f"{i+1}) ", align_thai=True)

        # 2. วัตถุประสงค์เชิงพฤติกรรม: template has 5 rows (9..13)
        diff_obj = len(objectives) - 5
        if diff_obj < 0:
            for r in range(13, 13 + diff_obj, -1):
                tbl1.Rows(r).Delete()
        elif diff_obj > 0:
            for _ in range(diff_obj):
                tbl1.Rows.Add(tbl1.Rows(13))
        for i, obj_txt in enumerate(objectives):
            set_cell_text(tbl1, 9 + i, obj_txt, prefix=f"{i+1}) ", align_thai=True)

        # 1. หัวข้อเนื้อหาประจำบท: template has 2 rows (2..3)
        diff_top = len(topics) - 2
        if diff_top > 0:
            for _ in range(diff_top):
                tbl1.Rows.Add(tbl1.Rows(3))
        for i, top_txt in enumerate(topics):
            set_cell_text(tbl1, 2 + i, top_txt, align_thai=False)

        # --- TABLE 2 (work bottom-to-top) ---
        # Rewrite T2 headers 1. -> 1) and 2. -> 2) cleanly if needed, keep template consistent
        # 2. การประเมินผล: template has 4 rows (8..11)
        diff_eva = len(evaluations) - 4
        if diff_eva < 0:
            for r in range(11, 11 + diff_eva, -1):
                tbl2.Rows(r).Delete()
        elif diff_eva > 0:
            for _ in range(diff_eva):
                tbl2.Rows.Add(tbl2.Rows(11))
        for i, ev_txt in enumerate(evaluations):
            set_cell_text(tbl2, 8 + i, ev_txt, prefix=f"2.{i+1}) ", align_thai=True, first_indent_pt=58.5)

        # 1. การวัดผล: template has 4 rows (3..6)
        diff_mea = len(measurements) - 4
        if diff_mea < 0:
            for r in range(6, 6 + diff_mea, -1):
                tbl2.Rows(r).Delete()
        elif diff_mea > 0:
            for _ in range(diff_mea):
                tbl2.Rows.Add(tbl2.Rows(6))
        for i, ms_txt in enumerate(measurements):
            set_cell_text(tbl2, 3 + i, ms_txt, prefix=f"1.{i+1}) ", align_thai=True, first_indent_pt=58.5)

        # Collapse consecutive empty paragraphs outside tables & remove trailing empty lines
        collapse_empty_paragraphs(doc)

        configure_section_book_layout(
            doc.Sections(1), mode="main", restart_at=1 if ch_num == 1 else None
        )
        doc.Content.LanguageID = WD_THAI
        doc.Content.LanguageIDOther = WD_THAI

        doc.Repaginate()
        pages = doc.ComputeStatistics(2)
        doc.SaveAs2(dst_path, FileFormat=WD_FORMAT_DOCX)
        doc.Close(0)
        print(f"Generated {dst_name} (Pages={pages}, Topics={len(topics)}, Obj={len(objectives)}, Met={len(methods)}, Mat={len(materials)})")
finally:
    word.Quit()

print("All 13 lesson plan files (Ch 1 - Ch 13) generated successfully!")
