import os
import re

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
FORM_DIR = os.path.join(ROOT_DIR, "course", "ฟอร์ม")
OUT_DIR = os.path.join(ROOT_DIR, "course", "docx-v2")
PDF_DIR = os.path.join(ROOT_DIR, "course", "pdf")
TOC_JSON_PATH = os.path.join(os.path.dirname(__file__), "toc_pages.json")

WD_YELLOW = 7
WD_NO_HIGHLIGHT = 0
WD_ALIGN_LEFT = 0
WD_ALIGN_CENTER = 1
WD_ALIGN_RIGHT = 2
WD_ALIGN_JUSTIFY = 3
WD_ALIGN_THAI_JUSTIFY = 9
WD_FORMAT_DOCX = 16
WD_FORMAT_PDF = 17
WD_THAI = 1054

WD_HEADER_PRIMARY = 1      # Odd pages when OddAndEvenPagesHeaderFooter is True
WD_HEADER_FIRST_PAGE = 2   # First page when DifferentFirstPageHeaderFooter is True
WD_HEADER_EVEN_PAGES = 3   # Even pages when OddAndEvenPagesHeaderFooter is True
WD_FIELD_PAGE = 33


def clear_header_footer_obj(hf_obj):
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
    clear_header_footer_obj(header_obj)
    rng = header_obj.Range
    rng.Text = ""
    if parenthesized:
        rng.InsertAfter("(")
        rng.Collapse(0)
        rng.Fields.Add(Range=rng, Type=WD_FIELD_PAGE, PreserveFormatting=False)
        header_obj.Range.InsertAfter(")")
    else:
        rng.Collapse(1)  # wdCollapseStart before '\r' so Fields.Add preserves paragraph format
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


def configure_section_book_layout(sec, mode="main", restart_at=None):
    """
    Configure duplex book layout on a Word Section:
    - MirrorMargins = True: Inside margin = 1.5" (108 pt), Outside margin = 1.0" (72 pt)
    - Top = 1.5" (108 pt), Bottom = 1.0" (72 pt)
    - DifferentFirstPageHeaderFooter = True (first page of section hides page number)
    - OddAndEvenPagesHeaderFooter = True (Odd page -> Right, Even page -> Left)
    mode:
      - 'cover': no page numbers anywhere
      - 'blank': blank even filler page, no page numbers shown, continues numbering
      - 'front': parenthesized page numbers (1), (2), ...
      - 'main' : Arabic page numbers 1, 2, ...
    """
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

    for hf_id in (WD_HEADER_PRIMARY, WD_HEADER_FIRST_PAGE, WD_HEADER_EVEN_PAGES):
        clear_header_footer_obj(sec.Headers(hf_id))
        clear_header_footer_obj(sec.Footers(hf_id))

    h_odd = sec.Headers(WD_HEADER_PRIMARY)
    h_even = sec.Headers(WD_HEADER_EVEN_PAGES)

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


def is_truly_empty_outside_para(p):
    if p.Range.Information(12):  # wdWithInTable
        return False
    raw = p.Range.Text
    if "\x0c" in raw or "\x0e" in raw or "\x07" in raw:
        return False
    if p.Range.InlineShapes.Count > 0 or p.Range.ShapeRange.Count > 0:
        return False
    return raw.strip() == ""


def collapse_empty_paragraphs(doc):
    """
    Collapse multiple consecutive empty paragraphs outside tables down to at most 1,
    and remove trailing empty paragraphs at the end of the document.
    """
    # 1. Collapse consecutive empty paragraphs outside tables
    for i in range(doc.Paragraphs.Count, 1, -1):
        p_curr = doc.Paragraphs(i)
        p_prev = doc.Paragraphs(i - 1)
        if is_truly_empty_outside_para(p_curr) and is_truly_empty_outside_para(p_prev):
            try:
                p_curr.Range.Delete()
            except Exception:
                pass

    # 2. Remove trailing empty paragraph(s) at document end if safe;
    #    if Word requires 1 mandatory paragraph after a final table, shrink it to 1pt so it never spills onto a blank page!
    while doc.Paragraphs.Count > 1:
        last_p = doc.Paragraphs(doc.Paragraphs.Count)
        if not is_truly_empty_outside_para(last_p):
            break
        prev_cnt = doc.Paragraphs.Count
        try:
            last_p.Range.Delete()
        except Exception:
            break
        if doc.Paragraphs.Count >= prev_cnt:
            try:
                last_p = doc.Paragraphs(doc.Paragraphs.Count)
                last_p.SpaceBefore = 0
                last_p.SpaceAfter = 0
                last_p.LineSpacingRule = 4  # wdLineSpaceExactly
                last_p.LineSpacing = 1
                last_p.Range.Font.Size = 1
                last_p.Range.Font.SizeBi = 1
            except Exception:
                pass
            break


def ensure_normal_style_sarabun(doc):
    """Force the document's Normal style to TH SarabunPSK 16pt so assigning Normal never reverts to Angsana/Cordia."""
    try:
        st = doc.Styles("Normal")
        st.Font.Name = "TH SarabunPSK"
        st.Font.NameBi = "TH SarabunPSK"
        st.Font.NameOther = "TH SarabunPSK"
        st.Font.Size = 16
        st.Font.SizeBi = 16
    except Exception:
        pass


def clean_thai_prose_segment(txt):
    """Ensure no stray ':' or '?' in plain Thai narration segments."""
    txt = txt.replace("?", "")
    # Remove colon ':' unless between digits like 16:9 or part of URL http:// / https://
    txt = re.sub(r"(?<!https)(?<!http)(?<!\d):(?!//|\d)", " ", txt)
    txt = re.sub(r" {2,}", " ", txt)
    return txt
