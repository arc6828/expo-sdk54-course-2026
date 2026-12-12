import json
import os
import sys
import win32com.client
from common_docx import (
    FORM_DIR,
    OUT_DIR,
    TOC_JSON_PATH,
    WD_ALIGN_CENTER,
    WD_ALIGN_LEFT,
    WD_ALIGN_RIGHT,
    WD_FORMAT_DOCX,
    WD_THAI,
    WD_YELLOW,
    collapse_empty_paragraphs,
    configure_section_book_layout,
    ensure_normal_style_sarabun,
)

sys.stdout.reconfigure(encoding="utf-8")

with open(TOC_JSON_PATH, "r", encoding="utf-8") as f:
    toc_data = json.load(f)

CHAPTER_TITLES = {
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


def odd_advance(pages):
    """Every merged file starts on an ODD page; if P is odd, 1 blank even page follows."""
    return pages + (pages % 2)


# Calculate exact odd-page-aligned cumulative page numbers for main content (08..35)
if "exact_merged" in toc_data and toc_data["exact_merged"].get("chap_start"):
    em = toc_data["exact_merged"]
    chap_plan_start = {int(k): int(v) for k, v in em["plan_start"].items()}
    chap_body_start = {int(k): int(v) for k, v in em["chap_start"].items()}
    bib_start_page = int(em["bib_start"])
    appendix_start_page = int(em["app_start"])
else:
    cur_page = 1
    chap_plan_start = {}
    chap_body_start = {}

    for ch in range(1, 14):
        ch_info = toc_data["toc"][str(ch)]
        chap_plan_start[ch] = cur_page
        cur_page += odd_advance(ch_info["plan_pages"])
        chap_body_start[ch] = cur_page
        cur_page += odd_advance(ch_info["chap_pages"])

    bib_start_page = cur_page
    cur_page += odd_advance(toc_data.get("ref_doc_pages", 4))
    appendix_start_page = cur_page

FIGURES_META = [
    ("1.1", "โครงสร้างโปรเจค React Native Expo SDK 54 และระบบไฟล์หลัก", 1),
    ("2.1", "แผนผังแกนหลัก (Main Axis) และแกนตัด (Cross Axis) ใน Flexbox", 2),
    ("3.1", "โครงสร้างลำดับชั้นของคอมโพเนนต์พื้นฐานและการส่งผ่าน Props", 3),
    ("4.1", "แผนผังการไหลของข้อมูลแบบทิศทางเดียวและการทำ Lifting State Up", 4),
    ("5.1", "กลไกการทำ Virtualization และ Windowing ของคอมโพเนนต์ FlatList", 5),
    ("6.1", "โครงสร้างไดเรกทอรี app/ และการจับคู่เส้นทางของ Expo Router", 6),
    ("7.1", "การจัดวางเลเยอร์แบบสัมบูรณ์ (Absolute Positioning) และการสลับธีม", 7),
    ("8.1", "วงจรการดึงข้อมูล REST API ร่วมกับการแคชด้วย AsyncStorage", 8),
    ("9.1", "สถาปัตยกรรมการขอสิทธิ์เข้าถึงพิกัดตำแหน่งและเซนเซอร์อุปกรณ์", 9),
    ("10.1", "สถาปัตยกรรม Backend-as-a-Service (BaaS) ของระบบฐานข้อมูล Supabase", 10),
    ("11.1", "แผนผังระบบจัดเก็บไฟล์ 3 รูปแบบ (Sandbox, Shared Media และ Cloud Storage)", 11),
    ("12.1", "กระบวนการยืนยันตัวตนด้วย JWT Token และการจัดเก็บผ่าน SecureStore", 12),
    ("13.1", "กระบวนการบิลด์และเผยแพร่แอปพลิเคชันบนคลาวด์ด้วย EAS Build", 13),
]


def set_font(rng, size=16, bold=False, highlight=False):
    rng.Font.Name = "TH SarabunPSK"
    rng.Font.NameBi = "TH SarabunPSK"
    rng.Font.NameOther = "TH SarabunPSK"
    rng.Font.Size = size
    rng.Font.SizeBi = size
    rng.Font.Bold = -1 if bold else 0
    rng.Font.BoldBi = -1 if bold else 0
    rng.HighlightColorIndex = WD_YELLOW if highlight else 0
    rng.LanguageID = WD_THAI
    rng.LanguageIDOther = WD_THAI


def build_chapter_toc_items(ch_list):
    items = []
    for ch in ch_list:
        ch_info = toc_data["toc"][str(ch)]
        plan_pg = chap_plan_start[ch]
        body_pg = chap_body_start[ch]
        if ch <= 10:
            items.append((f"แผนบริหารการสอนประจำบทที่ {ch}", "", str(plan_pg), True, 0))
        else:
            items.append(("แผนบริหารการสอนประจำบทที่ ", f"{ch}", str(plan_pg), True, 0))
        items.append((f"บทที่ {ch} ", CHAPTER_TITLES[ch], str(body_pg), True, 0))
        for sec_title, rel_pg in ch_info["sections"]:
            sec_pg = body_pg + rel_pg - 1
            items.append(("", sec_title, str(sec_pg), True, 24))
        sum_pg = body_pg + ch_info["summary_page"] - 1
        qz_pg = body_pg + ch_info["quiz_page"] - 1
        rf_pg = body_pg + ch_info["ref_page"] - 1
        items.append(("สรุป", "", str(sum_pg), True, 24))
        items.append(("แบบฝึกหัด", "", str(qz_pg), True, 24))
        items.append(("เอกสารอ้างอิง", "", str(rf_pg), True, 24))
    return items


word = win32com.client.Dispatch("Word.Application")
try:
    word.Visible = False
    word.DisplayAlerts = 0
except Exception:
    pass

try:
    # ==========================================
    # 1. Generate 05-Table.docx (widen page number column so 3-digit numbers never wrap)
    # ==========================================
    doc05 = word.Documents.Open(os.path.join(FORM_DIR, "05-Table.doc"), ReadOnly=True)
    ensure_normal_style_sarabun(doc05)
    doc05.Content.Text = ""
    configure_section_book_layout(doc05.Sections(1), mode="front")

    # Title: สารบัญตาราง (20pt Bold Center)
    p = doc05.Paragraphs(doc05.Paragraphs.Count)
    p.Style = doc05.Styles("Normal")
    p.Alignment = WD_ALIGN_CENTER
    p.FirstLineIndent = 0
    p.LeftIndent = 0
    p.SpaceAfter = 6
    p.KeepWithNext = -1
    r = p.Range
    r.End -= 1
    r.Text = "สารบัญตาราง"
    set_font(r, size=20, bold=True, highlight=False)
    doc05.Paragraphs.Add()

    # Column header: ตารางที่ ... หน้า
    p = doc05.Paragraphs(doc05.Paragraphs.Count)
    p.Style = doc05.Styles("Normal")
    p.Alignment = WD_ALIGN_LEFT
    p.FirstLineIndent = 0
    p.LeftIndent = 0
    p.SpaceAfter = 4
    p.KeepWithNext = -1
    p.TabStops.ClearAll()
    p.TabStops.Add(Position=415.0, Alignment=2, Leader=0)
    r = p.Range
    r.End -= 1
    r.Text = "ตารางที่\tหน้า"
    set_font(r, size=18, bold=True, highlight=False)
    doc05.Paragraphs.Add()

    tables_list = toc_data["tables"]
    p_tbl = doc05.Paragraphs(doc05.Paragraphs.Count)
    p_tbl.Style = doc05.Styles("Normal")
    p_tbl.FirstLineIndent = 0
    p_tbl.LeftIndent = 0
    rng_tbl = p_tbl.Range
    rng_tbl.End -= 1
    tbl05 = doc05.Tables.Add(rng_tbl, len(tables_list), 3)
    tbl05.Borders.Enable = False
    tbl05.Columns(1).Width = 42.0   # 0.58"
    tbl05.Columns(2).Width = 325.0  # 4.51"
    tbl05.Columns(3).Width = 48.0   # 0.67" -> plenty for 3-digit page numbers

    for r_idx, t_item in enumerate(tables_list, start=1):
        t_num = t_item["num"]
        t_title = t_item["title"]
        t_pg = chap_body_start[t_item["ch_num"]] + t_item["rel_page"] - 1

        c1 = tbl05.Cell(r_idx, 1).Range
        c1.End -= 1
        c1.Text = t_num
        c1.Paragraphs(1).Style = doc05.Styles("Normal")
        c1.Paragraphs(1).Alignment = WD_ALIGN_CENTER
        c1.Paragraphs(1).FirstLineIndent = 0
        set_font(c1, size=16, bold=False, highlight=True)

        c2 = tbl05.Cell(r_idx, 2).Range
        c2.End -= 1
        c2.Text = f"{t_title}\t"
        p2 = c2.Paragraphs(1)
        p2.Style = doc05.Styles("Normal")
        p2.Alignment = WD_ALIGN_LEFT
        p2.FirstLineIndent = 0
        p2.TabStops.ClearAll()
        p2.TabStops.Add(Position=314.0, Alignment=2, Leader=1)
        set_font(c2, size=16, bold=False, highlight=False)
        f_rng = tbl05.Cell(r_idx, 2).Range
        if f_rng.Find.Execute(FindText=t_title):
            f_rng.HighlightColorIndex = WD_YELLOW

        c3 = tbl05.Cell(r_idx, 3).Range
        c3.End -= 1
        c3.Text = str(t_pg)
        c3.Paragraphs(1).Style = doc05.Styles("Normal")
        c3.Paragraphs(1).Alignment = WD_ALIGN_RIGHT
        c3.Paragraphs(1).FirstLineIndent = 0
        set_font(c3, size=16, bold=False, highlight=True)

    collapse_empty_paragraphs(doc05)
    doc05.Repaginate()
    p05_pages = doc05.ComputeStatistics(2)
    doc05.SaveAs2(os.path.join(OUT_DIR, "05-Table.docx"), FileFormat=WD_FORMAT_DOCX)
    doc05.Close(0)
    print(f"Saved 05-Table.docx! Pages={p05_pages}")

    # ==========================================
    # 2. Generate 06-Figure.docx (widen page number column to 48pt so 3-digit numbers never wrap!)
    # ==========================================
    doc06 = word.Documents.Open(os.path.join(FORM_DIR, "06-Figure.doc"), ReadOnly=True)
    ensure_normal_style_sarabun(doc06)
    doc06.Content.Text = ""
    configure_section_book_layout(doc06.Sections(1), mode="front")

    p = doc06.Paragraphs(doc06.Paragraphs.Count)
    p.Style = doc06.Styles("Normal")
    p.Alignment = WD_ALIGN_CENTER
    p.FirstLineIndent = 0
    p.LeftIndent = 0
    p.SpaceAfter = 6
    p.KeepWithNext = -1
    r = p.Range
    r.End -= 1
    r.Text = "สารบัญภาพ"
    set_font(r, size=20, bold=True, highlight=False)
    doc06.Paragraphs.Add()

    p = doc06.Paragraphs(doc06.Paragraphs.Count)
    p.Style = doc06.Styles("Normal")
    p.Alignment = WD_ALIGN_LEFT
    p.FirstLineIndent = 0
    p.LeftIndent = 0
    p.SpaceAfter = 4
    p.KeepWithNext = -1
    p.TabStops.ClearAll()
    p.TabStops.Add(Position=415.0, Alignment=2, Leader=0)
    r = p.Range
    r.End -= 1
    r.Text = "ภาพที่\tหน้า"
    set_font(r, size=18, bold=True, highlight=False)
    doc06.Paragraphs.Add()

    p_fig = doc06.Paragraphs(doc06.Paragraphs.Count)
    p_fig.Style = doc06.Styles("Normal")
    p_fig.FirstLineIndent = 0
    p_fig.LeftIndent = 0
    rng_fig = p_fig.Range
    rng_fig.End -= 1
    tbl06 = doc06.Tables.Add(rng_fig, len(FIGURES_META), 3)
    tbl06.Borders.Enable = False
    tbl06.Columns(1).Width = 42.0   # 0.58"
    tbl06.Columns(2).Width = 325.0  # 4.51"
    tbl06.Columns(3).Width = 48.0   # 0.67" -> expanded for 3-digit page numbers!

    fig_rel_map = toc_data.get("figures_rel_pages", {})
    for r_idx, (f_num, f_title, ch_num) in enumerate(FIGURES_META, start=1):
        rel_pg = int(fig_rel_map.get(str(ch_num), 1))
        max_ch_pg = toc_data["toc"][str(ch_num)]["chap_pages"]
        rel_pg = max(1, min(rel_pg, max_ch_pg))
        f_pg = chap_body_start[ch_num] + rel_pg - 1

        c1 = tbl06.Cell(r_idx, 1).Range
        c1.End -= 1
        c1.Text = f_num
        c1.Paragraphs(1).Style = doc06.Styles("Normal")
        c1.Paragraphs(1).Alignment = WD_ALIGN_CENTER
        c1.Paragraphs(1).FirstLineIndent = 0
        set_font(c1, size=16, bold=False, highlight=True)

        c2 = tbl06.Cell(r_idx, 2).Range
        c2.End -= 1
        c2.Text = f"{f_title}\t"
        p2 = c2.Paragraphs(1)
        p2.Style = doc06.Styles("Normal")
        p2.Alignment = WD_ALIGN_LEFT
        p2.FirstLineIndent = 0
        p2.TabStops.ClearAll()
        p2.TabStops.Add(Position=314.0, Alignment=2, Leader=1)
        set_font(c2, size=16, bold=False, highlight=False)
        f_rng = tbl06.Cell(r_idx, 2).Range
        if f_rng.Find.Execute(FindText=f_title):
            f_rng.HighlightColorIndex = WD_YELLOW

        c3 = tbl06.Cell(r_idx, 3).Range
        c3.End -= 1
        c3.Text = str(f_pg)
        c3.Paragraphs(1).Style = doc06.Styles("Normal")
        c3.Paragraphs(1).Alignment = WD_ALIGN_RIGHT
        c3.Paragraphs(1).FirstLineIndent = 0
        set_font(c3, size=16, bold=False, highlight=True)

    collapse_empty_paragraphs(doc06)
    doc06.Repaginate()
    p06_pages = doc06.ComputeStatistics(2)
    doc06.SaveAs2(os.path.join(OUT_DIR, "06-Figure.docx"), FileFormat=WD_FORMAT_DOCX)
    doc06.Close(0)
    print(f"Saved 06-Figure.docx! Pages={p06_pages}")

    # ==========================================
    # 3. Generate 04-Content.docx
    #    - Fill Page 1 completely with zero unnecessary blank space
    #    - Put 'สารบัญ (ต่อ)' + 'หน้า' ONLY at the top of each new page (Pages 2..N)
    #    - Exact odd-page-aligned frontmatter & chapter page numbers
    # ==========================================
    def build_04_content(p04_est_pages):
        tbl_pg = 3 + odd_advance(p04_est_pages)
        fig_pg = tbl_pg + odd_advance(p05_pages)
        plant_pg = fig_pg + odd_advance(p06_pages)

        all_items = (
            [
                ("คำนำ", "", "(1)", False, 0),
                ("สารบัญ", "", "(3)", False, 0),
                ("สารบัญตาราง", "", f"({tbl_pg})", True, 0),
                ("สารบัญภาพ", "", f"({fig_pg})", True, 0),
                ("แผนบริหารการสอนประจำวิชา", "", f"({plant_pg})", True, 0),
            ]
            + build_chapter_toc_items(list(range(1, 14)))
            + [
                ("บรรณานุกรม", "", str(bib_start_page), True, 0),
                ("ภาคผนวก", "", str(appendix_start_page), True, 0),
            ]
        )

        doc04 = word.Documents.Open(os.path.join(FORM_DIR, "04-Content.doc"), ReadOnly=True)
        ensure_normal_style_sarabun(doc04)
        doc04.Content.Text = ""
        configure_section_book_layout(doc04.Sections(1), mode="front")

        def add_toc_header(is_cont, prev_pg=None):
            p_h = doc04.Paragraphs(doc04.Paragraphs.Count)
            p_h.Style = doc04.Styles("Normal")
            p_h.Alignment = WD_ALIGN_CENTER
            p_h.FirstLineIndent = 0
            p_h.LeftIndent = 0
            p_h.SpaceBefore = 0
            p_h.SpaceAfter = 6
            p_h.KeepWithNext = -1
            p_h.PageBreakBefore = 0
            r_h = p_h.Range
            r_h.End -= 1
            r_h.Text = "สารบัญ (ต่อ)" if is_cont else "สารบัญ"
            set_font(r_h, size=20, bold=True, highlight=False)
            if is_cont and prev_pg is not None:
                doc04.Repaginate()
                if p_h.Range.Information(3) <= prev_pg:
                    p_h.PageBreakBefore = -1
            doc04.Paragraphs.Add()

            p_sub = doc04.Paragraphs(doc04.Paragraphs.Count)
            p_sub.Style = doc04.Styles("Normal")
            p_sub.Alignment = WD_ALIGN_RIGHT
            p_sub.FirstLineIndent = 0
            p_sub.LeftIndent = 0
            p_sub.SpaceBefore = 0
            p_sub.SpaceAfter = 4
            p_sub.KeepWithNext = -1
            p_sub.PageBreakBefore = 0
            r_sub = p_sub.Range
            r_sub.End -= 1
            r_sub.Text = "หน้า"
            set_font(r_sub, size=18, bold=True, highlight=False)
            doc04.Paragraphs.Add()

        def fill_row(tbl, r_idx, item):
            pre, hl_txt, pg_str, hl_pg, ind = item
            row = tbl.Rows(r_idx)
            row.AllowBreakAcrossPages = 0

            c1 = tbl.Cell(r_idx, 1).Range
            c1.End -= 1
            c1.Text = f"{pre}{hl_txt}\t"
            p1 = c1.Paragraphs(1)
            p1.Style = doc04.Styles("Normal")
            p1.KeepWithNext = 0
            p1.PageBreakBefore = 0
            p1.LeftIndent = 0
            p1.FirstLineIndent = ind
            p1.Alignment = WD_ALIGN_LEFT
            p1.TabStops.ClearAll()
            p1.TabStops.Add(Position=356.0, Alignment=2, Leader=1)
            set_font(c1, size=16, bold=False, highlight=False)

            if hl_txt:
                f_rng = tbl.Cell(r_idx, 1).Range
                if f_rng.Find.Execute(FindText=hl_txt):
                    f_rng.HighlightColorIndex = WD_YELLOW

            c2 = tbl.Cell(r_idx, 2).Range
            c2.End -= 1
            c2.Text = str(pg_str)
            p2 = c2.Paragraphs(1)
            p2.Style = doc04.Styles("Normal")
            p2.KeepWithNext = 0
            p2.PageBreakBefore = 0
            p2.Alignment = WD_ALIGN_RIGHT
            p2.FirstLineIndent = 0
            set_font(c2, size=16, bold=False, highlight=hl_pg)

        rem = list(all_items)
        page_idx = 0
        prev_tbl_pg = None
        while rem:
            add_toc_header(is_cont=(page_idx > 0), prev_pg=prev_tbl_pg)
            chunk = rem[:40]  # At most ~34 rows fit on 1 A4 page

            p_t = doc04.Paragraphs(doc04.Paragraphs.Count)
            p_t.Style = doc04.Styles("Normal")
            p_t.KeepWithNext = 0
            p_t.PageBreakBefore = 0
            p_t.FirstLineIndent = 0
            p_t.LeftIndent = 0
            rng_t = p_t.Range
            rng_t.End -= 1

            tbl = doc04.Tables.Add(rng_t, len(chunk), 2)
            tbl.Borders.Enable = False
            tbl.Columns(1).Width = 367.0
            tbl.Columns(2).Width = 48.0

            for r_i, it in enumerate(chunk, start=1):
                fill_row(tbl, r_i, it)

            doc04.Paragraphs.Add()
            doc04.Repaginate()

            start_pg = tbl.Cell(1, 1).Range.Information(3)
            split_at = None
            for r_i in range(2, tbl.Rows.Count + 1):
                # Check both start and end of cell so wrapped rows don't overflow
                c_rng = tbl.Cell(r_i, 1).Range
                c_end_pg = doc04.Range(c_rng.End - 2, c_rng.End - 1).Information(3)
                if c_end_pg > start_pg:
                    split_at = r_i
                    break

            if split_at is None:
                rem = rem[len(chunk) :]
            else:
                for del_r in range(tbl.Rows.Count, split_at - 1, -1):
                    tbl.Rows(del_r).Delete()
                fit_count = split_at - 1
                rem = rem[fit_count:]

            prev_tbl_pg = start_pg
            page_idx += 1

        collapse_empty_paragraphs(doc04)
        doc04.Repaginate()
        actual_pages = doc04.ComputeStatistics(2)
        return doc04, actual_pages

    doc04, p04_pages = build_04_content(6)
    if odd_advance(p04_pages) != odd_advance(6):
        doc04.Close(0)
        doc04, p04_pages = build_04_content(p04_pages)

    doc04.SaveAs2(os.path.join(OUT_DIR, "04-Content.docx"), FileFormat=WD_FORMAT_DOCX)
    doc04.Close(0)
    print(f"Saved 04-Content.docx! Pages={p04_pages}")
finally:
    word.Quit()
