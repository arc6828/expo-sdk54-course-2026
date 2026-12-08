import os
import sys
import win32com.client
from common_docx import (
    FORM_DIR,
    OUT_DIR,
    WD_ALIGN_THAI_JUSTIFY,
    WD_FORMAT_DOCX,
    WD_THAI,
    WD_YELLOW,
    collapse_empty_paragraphs,
    configure_section_book_layout,
)

sys.stdout.reconfigure(encoding="utf-8")
os.makedirs(OUT_DIR, exist_ok=True)

word = win32com.client.Dispatch("Word.Application")
try:
    word.Visible = False
    word.DisplayAlerts = 0
except Exception:
    pass


def fill_form_fields(doc, values):
    count = doc.FormFields.Count
    assert count == len(values), f"Expected {len(values)} fields, got {count}"
    for idx in range(count, 0, -1):
        ff = doc.FormFields(idx)
        rng = ff.Range
        val = values[idx - 1]
        rng.Text = val
        rng.HighlightColorIndex = WD_YELLOW
        rng.Font.Name = "TH SarabunPSK"
        rng.Font.NameBi = "TH SarabunPSK"
        rng.Font.NameOther = "TH SarabunPSK"
        rng.LanguageID = WD_THAI
        rng.LanguageIDOther = WD_THAI
    doc.Content.LanguageID = WD_THAI
    doc.Content.LanguageIDOther = WD_THAI


try:
    # 1. 01-CoverOut.doc -> 01-CoverOut.docx
    doc1 = word.Documents.Open(os.path.join(FORM_DIR, "01-CoverOut.doc"), ReadOnly=True)
    fill_form_fields(
        doc1,
        [
            "ประกอบการสอน",
            "การพัฒนาแอปพลิเคชันบนอุปกรณ์เคลื่อนที่",
            "ชวลิต โควีระวงศ์",
            "วิทยาศาสตร์และเทคโนโลยี",
            "2568",
        ],
    )
    configure_section_book_layout(doc1.Sections(1), mode="cover")
    doc1.Repaginate()
    while doc1.ComputeStatistics(2) > 1:
        deleted = False
        for pi in range(doc1.Paragraphs.Count, 1, -1):
            if doc1.Paragraphs(pi).Range.Text.strip() == "":
                doc1.Paragraphs(pi).Range.Delete()
                deleted = True
                break
        if not deleted:
            break
        doc1.Repaginate()
    dst1 = os.path.join(OUT_DIR, "01-CoverOut.docx")
    doc1.SaveAs2(dst1, FileFormat=WD_FORMAT_DOCX)
    doc1.Close(0)
    print("Saved:", dst1)

    # 2. 02-CoverIn.doc -> 02-CoverIn.docx
    doc2 = word.Documents.Open(os.path.join(FORM_DIR, "02-CoverIn.doc"), ReadOnly=True)
    fill_form_fields(
        doc2,
        [
            "ประกอบการสอน",
            "การพัฒนาแอปพลิเคชันบนอุปกรณ์เคลื่อนที่",
            "ชวลิต โควีระวงศ์",
            "M.Eng.",
            "Information and communication technology for Embedded Systems",
            "วิทยาศาสตร์และเทคโนโลยี",
            "2568",
        ],
    )
    configure_section_book_layout(doc2.Sections(1), mode="cover")
    doc2.Repaginate()
    while doc2.ComputeStatistics(2) > 1:
        deleted = False
        for pi in range(doc2.Paragraphs.Count, 1, -1):
            if doc2.Paragraphs(pi).Range.Text.strip() == "":
                doc2.Paragraphs(pi).Range.Delete()
                deleted = True
                break
        if not deleted:
            break
        doc2.Repaginate()
    dst2 = os.path.join(OUT_DIR, "02-CoverIn.docx")
    doc2.SaveAs2(dst2, FileFormat=WD_FORMAT_DOCX)
    doc2.Close(0)
    print("Saved:", dst2)

    # 3. 03-Intro2.doc -> 03-Intro2.docx
    doc3 = word.Documents.Open(os.path.join(FORM_DIR, "03-Intro2.doc"), ReadOnly=True)
    fill_form_fields(
        doc3,
        [
            "ประกอบการสอน",
            "การพัฒนาแอปพลิเคชันบนอุปกรณ์เคลื่อนที่",
            "SCS337",
            "2",
            "2568",
            "13",
            "1-2",
            "ในการเข้าใจหลักการและกระบวนการพัฒนาแอปพลิเคชันบนอุปกรณ์เคลื่อนที่อย่างเป็นระบบ ทั้งรูปแบบออนไลน์และออฟไลน์ การใช้เทคโนโลยี React Native, Expo, Expo Router และ Supabase ในการพัฒนาแอปพลิเคชัน การออกแบบและพัฒนาส่วนติดต่อผู้ใช้ (UI) และประสบการณ์ผู้ใช้ (UX) การเขียนโปรแกรมเชิงฟังก์ชัน การจัดการข้อมูลในเครื่องและฐานข้อมูลคลาวด์ การทำระบบยืนยันตัวตน การอัปโหลดข้อมูล การทำงานร่วมกับพิกัดตำแหน่ง แผนที่ และเซนเซอร์อุปกรณ์ ตลอดจนการทดสอบ แก้ไขข้อผิดพลาด และการเผยแพร่แอปพลิเคชันบนแพลตฟอร์มมาตรฐานอย่างมีจริยธรรม",
            "ประกอบการสอน",
            "การพัฒนาแอปพลิเคชันบนอุปกรณ์เคลื่อนที่",
            "ประกอบการสอน",
            "ชวลิต โควีระวงศ์",
            "28 ตุลาคม 2568",
        ],
    )
    for p_idx in [3, 4, 5]:
        doc3.Paragraphs(p_idx).Alignment = WD_ALIGN_THAI_JUSTIFY
    configure_section_book_layout(doc3.Sections(1), mode="front", restart_at=1)
    dst3 = os.path.join(OUT_DIR, "03-Intro2.docx")
    doc3.SaveAs2(dst3, FileFormat=WD_FORMAT_DOCX)
    doc3.Close(0)
    print("Saved:", dst3)
finally:
    word.Quit()
