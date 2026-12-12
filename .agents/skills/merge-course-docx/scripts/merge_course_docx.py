import argparse
import glob
import os
import re
import sys
import win32com.client

sys.stdout.reconfigure(encoding="utf-8")

WD_STORY = 6
WD_SECTION_BREAK_NEXT_PAGE = 2
WD_HEADER_FOOTER_PRIMARY = 1      # Odd pages when OddAndEvenPagesHeaderFooter is True
WD_HEADER_FOOTER_FIRST_PAGE = 2   # First page when DifferentFirstPageHeaderFooter is True
WD_HEADER_FOOTER_EVEN_PAGES = 3   # Even pages when OddAndEvenPagesHeaderFooter is True
WD_FIELD_PAGE = 33
WD_ALIGN_LEFT = 0
WD_ALIGN_RIGHT = 2
WD_FORMAT_DOCX = 16
WD_FORMAT_PDF = 17
WD_NO_HIGHLIGHT = 0


def clear_hf(hf_obj):
    hf_obj.LinkToPrevious = False
    try:
        while hf_obj.Range.Frames.Count > 0:
            hf_obj.Range.Frames(1).Delete()
    except Exception:
        pass
    try:
        while hf_obj.Shapes.Count > 0:
            hf_obj.Shapes(1).Delete()
    except Exception:
        pass
    hf_obj.Range.Text = ""


def set_header_page_field(header_obj, align=WD_ALIGN_RIGHT, parenthesized=False):
    """Set PAGE field in TH SarabunPSK 16pt (Odd=Right, Even=Left, optional parentheses)."""
    clear_hf(header_obj)
    rng = header_obj.Range
    rng.Text = ""
    if parenthesized:
        rng.InsertAfter("(")
        rng.Collapse(0)
        rng.Fields.Add(Range=rng, Type=WD_FIELD_PAGE, PreserveFormatting=False)
        header_obj.Range.InsertAfter(")")
    else:
        rng.Collapse(1)  # wdCollapseStart before '\r' so Fields.Add preserves paragraph alignment
        rng.Fields.Add(Range=rng, Type=WD_FIELD_PAGE, PreserveFormatting=False)

    full_rng = header_obj.Range
    full_rng.Font.Name = "TH SarabunPSK"
    full_rng.Font.NameBi = "TH SarabunPSK"
    full_rng.Font.NameOther = "TH SarabunPSK"
    full_rng.Font.Size = 16
    full_rng.Font.SizeBi = 16
    full_rng.Font.Bold = 0
    full_rng.Font.BoldBi = 0
    full_rng.HighlightColorIndex = WD_NO_HIGHLIGHT
    for p in full_rng.Paragraphs:
        p.Alignment = align
        p.LeftIndent = 0
        p.RightIndent = 0
        p.FirstLineIndent = 0


def configure_section(sec, mode, restart_at=None):
    ps = sec.PageSetup
    if mode != "cover":
        ps.TopMargin = 108.0
        ps.BottomMargin = 72.0
    ps.HeaderDistance = 72.0  # Header from Top = 1.0 inch (72 pt)
    ps.FooterDistance = 36.0
    ps.MirrorMargins = -1
    ps.LeftMargin = 108.0   # Inside margin (1.5 in)
    ps.RightMargin = 72.0   # Outside margin (1.0 in)
    ps.Gutter = 0.0

    ps.DifferentFirstPageHeaderFooter = -1
    ps.OddAndEvenPagesHeaderFooter = -1

    for hf_id in (WD_HEADER_FOOTER_PRIMARY, WD_HEADER_FOOTER_FIRST_PAGE, WD_HEADER_FOOTER_EVEN_PAGES):
        clear_hf(sec.Headers(hf_id))
        clear_hf(sec.Footers(hf_id))

    h_odd = sec.Headers(WD_HEADER_FOOTER_PRIMARY)
    h_even = sec.Headers(WD_HEADER_FOOTER_EVEN_PAGES)

    if mode == "cover":
        pass
    elif mode == "blank":
        h_odd.PageNumbers.RestartNumberingAtSection = False
    elif mode == "front":
        set_header_page_field(h_odd, align=WD_ALIGN_RIGHT, parenthesized=True)
        set_header_page_field(h_even, align=WD_ALIGN_LEFT, parenthesized=True)
        if restart_at is not None:
            h_odd.PageNumbers.RestartNumberingAtSection = True
            h_odd.PageNumbers.StartingNumber = restart_at
        else:
            h_odd.PageNumbers.RestartNumberingAtSection = False
    elif mode == "main":
        set_header_page_field(h_odd, align=WD_ALIGN_RIGHT, parenthesized=False)
        set_header_page_field(h_even, align=WD_ALIGN_LEFT, parenthesized=False)
        if restart_at is not None:
            h_odd.PageNumbers.RestartNumberingAtSection = True
            h_odd.PageNumbers.StartingNumber = restart_at
        else:
            h_odd.PageNumbers.RestartNumberingAtSection = False


def mode_for_file(f_num):
    if f_num in (1, 2):
        return ("cover", None)
    if f_num == 3:
        return ("front", 1)
    if 4 <= f_num <= 7:
        return ("front", None)
    if f_num == 8:
        return ("main", 1)
    return ("main", None)


def clear_all_highlights(doc):
    """Remove all yellow highlights in document body and tables."""
    doc.Content.HighlightColorIndex = WD_NO_HIGHLIGHT
    for tbl in doc.Tables:
        tbl.Range.HighlightColorIndex = WD_NO_HIGHLIGHT


def get_sorted_chapter_files(src_dir):
    """Return sorted list of (file_num, abs_path) for 01-*.docx through 35-*.docx."""
    all_files = glob.glob(os.path.join(src_dir, "*.docx"))
    matched = []
    for f in all_files:
        base = os.path.basename(f)
        if base.startswith("~$") or base.startswith("00-"):
            continue
        m = re.match(r"^(\d{2})-", base)
        if m:
            num = int(m.group(1))
            if 1 <= num <= 99:
                matched.append((num, os.path.abspath(f)))
    matched.sort(key=lambda x: x[0])
    return matched


def trim_trailing_insert_para(sec):
    """Remove the 1 extra trailing empty paragraph created by InsertFile at end of section."""
    sec_paras = sec.Range.Paragraphs
    if sec_paras.Count > 1:
        last_p = sec_paras(sec_paras.Count)
        if not last_p.Range.Information(12):
            raw = last_p.Range.Text
            if "\x0c" not in raw and "\x07" not in raw and raw.strip() == "":
                try:
                    last_p.Range.Delete()
                except Exception:
                    pass


def merge_course_files(src_dir, out_docx, out_pdf, out_clean_docx=None, out_clean_pdf=None):
    src_dir = os.path.abspath(src_dir)
    files = get_sorted_chapter_files(src_dir)
    if not files:
        print(f"[ERROR] No numbered .docx files (01..35) found in {src_dir}")
        sys.exit(1)

    print(f"Found {len(files)} files to merge from: {src_dir}")
    for num, p in files:
        print(f"  [{num:02d}] {os.path.basename(p)}")
    print("-" * 60)

    word = win32com.client.Dispatch("Word.Application")
    try:
        word.Visible = False
    except Exception:
        pass
    try:
        word.DisplayAlerts = 0
    except Exception:
        pass

    try:
        # Open the first file (01-CoverOut.docx) as the base document
        first_num, first_path = files[0]
        master_doc = word.Documents.Open(first_path, ReadOnly=True)
        try:
            st_norm = master_doc.Styles("Normal")
            st_norm.Font.Name = "TH SarabunPSK"
            st_norm.Font.NameBi = "TH SarabunPSK"
            st_norm.Font.NameOther = "TH SarabunPSK"
            st_norm.Font.Size = 16
            st_norm.Font.SizeBi = 16
        except Exception:
            pass
        configure_section(master_doc.Sections(1), *mode_for_file(first_num))
        section_records = [(first_num, os.path.basename(first_path), *mode_for_file(first_num))]

        sel = word.Selection

        for idx, (f_num, f_path) in enumerate(files[1:], start=2):
            master_doc.Repaginate()
            cur_pages = master_doc.ComputeStatistics(2)

            # Duplex odd-page rule: if previous file ended on an ODD physical page,
            # the next page is EVEN -> insert a blank even filler section first!
            if cur_pages % 2 == 1:
                sel.EndKey(WD_STORY)
                sel.InsertBreak(WD_SECTION_BREAK_NEXT_PAGE)
                blank_sec_idx = master_doc.Sections.Count
                configure_section(master_doc.Sections(blank_sec_idx), "blank", None)
                section_records.append((0, "[BLANK-EVEN]", "blank", None))

            prev_sec_count = master_doc.Sections.Count
            sel.EndKey(WD_STORY)
            sel.InsertBreak(WD_SECTION_BREAK_NEXT_PAGE)
            sel.InsertFile(FileName=f_path)

            new_sec_count = master_doc.Sections.Count
            trim_trailing_insert_para(master_doc.Sections(new_sec_count))

            m_mode, m_restart = mode_for_file(f_num)
            for s_i in range(prev_sec_count + 1, new_sec_count + 1):
                r_at = m_restart if s_i == prev_sec_count + 1 else None
                configure_section(master_doc.Sections(s_i), m_mode, r_at)
                section_records.append((f_num, os.path.basename(f_path), m_mode, r_at))

            master_doc.Repaginate()
            start_phys = master_doc.Sections(prev_sec_count + 1).Range.Characters(1).Information(3)
            end_phys = master_doc.ComputeStatistics(2)
            print(
                f"  Merged [{idx:02d}/{len(files):02d}]: {os.path.basename(f_path):22s} "
                f"| PhysPg {start_phys:3d}..{end_phys:3d} (OddStart={start_phys % 2 == 1})"
            )

        print("-" * 60)
        print("Re-verifying section headers, mirror margins, and page fields...")

        assert master_doc.Sections.Count == len(section_records), (
            f"Section count mismatch: {master_doc.Sections.Count} vs {len(section_records)}"
        )

        for s_idx, (f_num, fname, m_mode, m_restart) in enumerate(section_records, start=1):
            configure_section(master_doc.Sections(s_idx), m_mode, m_restart)

        master_doc.Fields.Update()
        master_doc.Repaginate()
        total_pages = master_doc.ComputeStatistics(2)
        print(f"Total merged physical pages: {total_pages}")

        # Verify every file section starts on an ODD physical page
        bad_parity = []
        for s_idx, (f_num, fname, m_mode, m_restart) in enumerate(section_records, start=1):
            if f_num == 0:
                continue
            phys_pg = master_doc.Sections(s_idx).Range.Characters(1).Information(3)
            adj_pg = master_doc.Sections(s_idx).Range.Characters(1).Information(1)
            if phys_pg % 2 == 0:
                bad_parity.append((s_idx, fname, phys_pg, adj_pg))
        if bad_parity:
            print("[ERROR] Sections starting on EVEN physical page:", bad_parity)
        else:
            print("[VERIFIED] All 35 file sections start on ODD physical pages!")

        # 1. Save Highlighted Merged DOCX and PDF
        if out_docx:
            out_docx = os.path.abspath(out_docx)
            os.makedirs(os.path.dirname(out_docx), exist_ok=True)
            master_doc.SaveAs2(out_docx, FileFormat=WD_FORMAT_DOCX)
            print(f"[OK] Saved Highlighted DOCX : {out_docx}")

        if out_pdf:
            out_pdf = os.path.abspath(out_pdf)
            os.makedirs(os.path.dirname(out_pdf), exist_ok=True)
            master_doc.SaveAs2(out_pdf, FileFormat=WD_FORMAT_PDF)
            print(f"[OK] Saved Highlighted PDF  : {out_pdf}")

        # 2. Save Clean (No Highlight) Merged DOCX and PDF
        if out_clean_docx or out_clean_pdf:
            print("Removing yellow highlights for Clean version...")
            clear_all_highlights(master_doc)
            if out_clean_docx:
                out_clean_docx = os.path.abspath(out_clean_docx)
                os.makedirs(os.path.dirname(out_clean_docx), exist_ok=True)
                master_doc.SaveAs2(out_clean_docx, FileFormat=WD_FORMAT_DOCX)
                print(f"[OK] Saved Clean DOCX       : {out_clean_docx}")
            if out_clean_pdf:
                out_clean_pdf = os.path.abspath(out_clean_pdf)
                os.makedirs(os.path.dirname(out_clean_pdf), exist_ok=True)
                master_doc.SaveAs2(out_clean_pdf, FileFormat=WD_FORMAT_PDF)
                print(f"[OK] Saved Clean PDF        : {out_clean_pdf}")

        master_doc.Close(0)
    finally:
        try:
            word.Quit()
        except Exception:
            pass

    print("-" * 60)
    print("Merge completed successfully!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Merge all numbered course .docx files (01..35) into a single master .docx and .pdf."
    )
    parser.add_argument(
        "--src",
        default=r"course\docx-v2",
        help="Source directory containing numbered .docx files (default: course/docx-v2)",
    )
    parser.add_argument(
        "--out-docx",
        default=r"course\docx-v2\00-All-Merged.docx",
        help="Output path for merged .docx with yellow highlights",
    )
    parser.add_argument(
        "--out-pdf",
        default=r"course\pdf\00-All-Merged.pdf",
        help="Output path for merged .pdf with yellow highlights",
    )
    parser.add_argument(
        "--out-clean-docx",
        default=r"course\docx-v2\00-All-Merged-Clean.docx",
        help="Output path for clean merged .docx (without yellow highlights)",
    )
    parser.add_argument(
        "--out-clean-pdf",
        default=r"course\pdf\00-All-Merged-Clean.pdf",
        help="Output path for clean merged .pdf (without yellow highlights)",
    )
    args = parser.parse_args()
    merge_course_files(
        src_dir=args.src,
        out_docx=args.out_docx,
        out_pdf=args.out_pdf,
        out_clean_docx=args.out_clean_docx,
        out_clean_pdf=args.out_clean_pdf,
    )
