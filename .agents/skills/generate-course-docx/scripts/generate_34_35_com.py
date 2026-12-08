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
)

sys.stdout.reconfigure(encoding="utf-8")
os.makedirs(OUT_DIR, exist_ok=True)
ch_dirs = sorted(glob.glob(os.path.join(ROOT_DIR, "course", "chapter-*")))

# Collect all unique APA references across 13 chapters
refs = set()
for ch_dir in ch_dirs:
    p = os.path.join(ch_dir, "02-content.md")
    with open(p, "r", encoding="utf-8") as f:
        in_ref = False
        for line in f:
            s = line.strip()
            if s.startswith("## ") and "แหล่งข้อมูลอ้างอิง" in s:
                in_ref = True
                continue
            if in_ref:
                if s.startswith("---") or s.startswith("←") or s.startswith("[กลับหน้า"):
                    break
                if s.startswith("* ") or s.startswith("- "):
                    refs.add(s[2:].strip())

sorted_refs = sorted(refs, key=lambda x: x.lower())


def write_formatted_para(
    doc,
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

    pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")
    segments = []
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            seg = text[pos : m.start()]
            if sanitize_prose:
                seg = clean_thai_prose_segment(seg)
            segments.append(("plain", seg))
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            if sanitize_prose:
                inner = clean_thai_prose_segment(inner)
            segments.append(("bold", inner))
        elif tok.startswith("`") and tok.endswith("`"):
            segments.append(("code", tok[1:-1]))
        elif tok.startswith("*") and tok.endswith("*"):
            inner = tok[1:-1]
            if sanitize_prose:
                inner = clean_thai_prose_segment(inner)
            segments.append(("italic", inner))
        pos = m.end()
    if pos < len(text):
        seg = text[pos:]
        if sanitize_prose:
            seg = clean_thai_prose_segment(seg)
        segments.append(("plain", seg))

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
                srng.Font.Size = 10.5
        offset += slen

    doc.Paragraphs.Add()


word = win32com.client.Dispatch("Word.Application")
try:
    word.Visible = False
    word.DisplayAlerts = 0
except Exception:
    pass

try:
    # =========================================================================
    # 1. Generate 34-Reference.docx
    #    Page 1: 'บรรณานุกรม' floating in center of page (20pt Bold + Center)
    #    Page Break -> Heading 'บรรณานุกรม' (20pt Bold + Center) + APA entries
    # =========================================================================
    src34 = os.path.join(FORM_DIR, "34-Reference.doc")
    dst34 = os.path.join(OUT_DIR, "34-Reference.docx")
    doc34 = word.Documents.Open(src34, ReadOnly=True)
    doc34.Content.Text = ""

    # Page 1 floating divider title (vertically centered via SpaceBefore=260pt)
    write_formatted_para(
        doc34,
        "บรรณานุกรม",
        font_size=20,
        bold=True,
        align=WD_ALIGN_CENTER,
        first_indent_pt=0,
        space_before_pt=260,
        space_after_pt=0,
        yellow=False,
    )

    # Page Break -> Page 2 heading (20pt Bold + Center)
    write_formatted_para(
        doc34,
        "บรรณานุกรม",
        font_size=20,
        bold=True,
        align=WD_ALIGN_CENTER,
        first_indent_pt=0,
        space_before_pt=0,
        space_after_pt=12,
        yellow=False,
        keep_with_next=True,
        page_break_before=True,
    )

    for ref_txt in sorted_refs:
        write_formatted_para(
            doc34,
            ref_txt,
            font_size=16,
            bold=False,
            align=WD_ALIGN_LEFT,
            first_indent_pt=-36,
            left_indent_pt=36,
            space_after_pt=3,
            yellow=True,
            sanitize_prose=False,
        )

    collapse_empty_paragraphs(doc34)
    configure_section_book_layout(doc34.Sections(1), mode="main")

    doc34.Content.LanguageID = WD_THAI
    doc34.Content.LanguageIDOther = WD_THAI
    doc34.Repaginate()
    pages34 = doc34.ComputeStatistics(2)
    doc34.SaveAs2(dst34, FileFormat=WD_FORMAT_DOCX)
    doc34.Close(0)
    print(f"Generated 34-Reference.docx (Pages={pages34}, Refs={len(sorted_refs)})")

    # =========================================================================
    # 2. Generate 35-Appendix.docx
    #    Page 1: 'ภาคผนวก' floating in center of page (20pt Bold + Center)
    #    Page Break -> Heading 'ภาคผนวก' (20pt Bold + Center)
    #    NO Bullet Lists, NO ':' in Thai narration, NO bold before ':'
    # =========================================================================
    src35 = os.path.join(FORM_DIR, "35-Appendix.doc")
    dst35 = os.path.join(OUT_DIR, "35-Appendix.docx")
    doc35 = word.Documents.Open(src35, ReadOnly=True)
    doc35.Content.Text = ""

    # Page 1 floating divider title
    write_formatted_para(
        doc35,
        "ภาคผนวก",
        font_size=20,
        bold=True,
        align=WD_ALIGN_CENTER,
        first_indent_pt=0,
        space_before_pt=260,
        space_after_pt=0,
        yellow=False,
    )

    # Page Break -> Page 2 heading (20pt Bold + Center)
    write_formatted_para(
        doc35,
        "ภาคผนวก",
        font_size=20,
        bold=True,
        align=WD_ALIGN_CENTER,
        first_indent_pt=0,
        space_before_pt=0,
        space_after_pt=12,
        yellow=False,
        keep_with_next=True,
        page_break_before=True,
    )

    appendix_items = [
        ("H", "ภาคผนวก ก สรุปคำสั่งสำคัญของ Expo CLI และ EAS CLI สำหรับ Expo SDK 54"),
        (
            "P",
            "ในการพัฒนาแอปพลิเคชันบนอุปกรณ์เคลื่อนที่ด้วยเฟรมเวิร์ก React Native และชุดเครื่องมือ Expo SDK 54 ผู้พัฒนาสามารถใช้งานชุดคำสั่งมาตรฐานผ่านหน้าต่าง Terminal หรือ PowerShell เพื่อบริหารจัดการวงจรชีวิตของโครงการอย่างเป็นระบบ ตั้งแต่การสร้างโครงการเริ่มต้น การรันเซิร์ฟเวอร์สำหรับนักพัฒนา การจัดการไลบรารีที่เข้ากันได้ ตลอดจนการคอมไพล์และเผยแพร่แอปพลิเคชันขึ้นสู่ระบบคลาวด์",
        ),
        ("B", "1) คำสั่งจัดการโครงการและการรันเซิร์ฟเวอร์นักพัฒนาด้วย Expo CLI"),
        (
            "P",
            "การเริ่มต้นสร้างโครงการใหม่ใช้คำสั่ง `npx create-expo-app@latest <project-name>` เพื่อดาวน์โหลดและติดตั้งโครงสร้างโครงการมาตรฐานของ Expo SDK 54 หากผู้เรียนต้องการล้างหน้าจอตัวอย่างเริ่มต้นให้เหลือเพียงโครงสร้างว่างเปล่าสำหรับเริ่มเขียนโค้ดด้วยตนเอง สามารถรันคำสั่ง `npm run reset-project` ซึ่งระบบจะย้ายไฟล์ตัวอย่างเดิมไปสำรองไว้และสร้างโฟลเดอร์ `app/` ขึ้นมาใหม่",
        ),
        (
            "P",
            "สำหรับการทดสอบการทำงานระหว่างพัฒนา ให้ใช้คำสั่ง `npx expo start` เพื่อเปิดเซิร์ฟเวอร์ Metro Bundler และสร้างรหัส QR Code สำหรับสแกนทดสอบผ่านแอปพลิเคชัน Expo Go บนสมาร์ทโฟน ในกรณีที่พบปัญหาการโหลดโมดูลค้างหรือข้อมูลแคชเดิมรบกวนการทำงาน สามารถใช้คำสั่ง `npx expo start --clear` เพื่อล้างหน่วยความจำแคชก่อนเริ่มเซิร์ฟเวอร์ใหม่ นอกจากนี้เมื่อต้องการติดตั้งแพ็กเกจเสริมควรใช้คำสั่ง `npx expo install <package-name>` เพื่อให้ระบบเลือกเวอร์ชันของไลบรารีที่เข้ากันได้กับ Expo SDK 54 โดยอัตโนมัติ และสามารถตรวจสอบความสมบูรณ์ของการตั้งค่าโครงการรวมถึงไฟล์ `app.json` ได้ด้วยคำสั่ง `npx expo-doctor`",
        ),
        ("B", "2) คำสั่งคอมไพล์และเผยแพร่แอปพลิเคชันด้วย EAS CLI"),
        (
            "P",
            "กระบวนการสร้างไฟล์ติดตั้งสำหรับใช้งานจริงอาศัยเครื่องมือ Expo Application Services โดยเริ่มจากการติดตั้งชุดคำสั่งแบบ Global ลงในเครื่องคอมพิวเตอร์ด้วยคำสั่ง `npm install -g eas-cli` จากนั้นทำการยืนยันตัวตนเข้าสู่บัญชีผู้ใช้ด้วยคำสั่ง `eas login` และสร้างไฟล์กำหนดค่าการบิลด์เริ่มต้นด้วยคำสั่ง `eas build:configure` ซึ่งจะสร้างไฟล์ `eas.json` สำหรับแยกโปรไฟล์การคอมไพล์ตามวัตถุประสงค์การใช้งาน",
        ),
        (
            "P",
            "เมื่อต้องการสร้างไฟล์ติดตั้งนามสกุล `.apk` สำหรับนำไปทดสอบบนอุปกรณ์ระบบปฏิบัติการ Android โดยตรง ให้รันคำสั่ง `eas build --platform android --profile preview` ส่วนการสร้างไฟล์สำหรับเผยแพร่จริงขึ้นสู่ร้านค้าแอปพลิเคชันใช้คำสั่ง `eas build --platform all --profile production` เพื่อสร้างไฟล์ `.aab` สำหรับ Google Play และไฟล์ `.ipa` สำหรับ Apple App Store และเมื่อกระบวนการคอมไพล์บนคลาวด์เสร็จสมบูรณ์ สามารถส่งไฟล์แอปพลิเคชันขึ้นสู่ระบบร้านค้าได้โดยตรงด้วยคำสั่ง `eas submit --platform all`",
        ),
        ("H", "ภาคผนวก ข แนวทางการแก้ไขปัญหาที่พบบ่อยในการพัฒนาแอปพลิเคชัน"),
        (
            "P",
            "เนื้อหาในส่วนนี้รวบรวมสาเหตุและแนวทางการแก้ไขข้อผิดพลาดทางเทคนิคที่ผู้เรียนมักพบในระหว่างการฝึกปฏิบัติการพัฒนาแอปพลิเคชันบนอุปกรณ์เคลื่อนที่ เพื่อให้สามารถวิเคราะห์และแก้ไขปัญหาได้อย่างรวดเร็ว",
        ),
        ("B", "1) สมาร์ทโฟนสแกนรหัส QR Code แล้วไม่สามารถเชื่อมต่อกับ Metro Bundler ได้"),
        (
            "P",
            "ปัญหานี้มักมีสาเหตุมาจากเครื่องคอมพิวเตอร์และสมาร์ทโฟนเชื่อมต่อเครือข่ายไร้สาย Wi-Fi คนละวงแลนกัน หรือระบบรักษาความปลอดภัย Firewall ของเครื่องคอมพิวเตอร์ปิดกั้นการเชื่อมต่อผ่านพอร์ต `8081` แนวทางการแก้ไขทำได้โดยตรวจสอบให้อุปกรณ์ทั้งสองเครื่องเชื่อมต่ออยู่ในเครือข่ายเดียวกันและตั้งค่าเครือข่ายเป็นแบบส่วนตัว หรือเลือกเปิดเซิร์ฟเวอร์ผ่านโหมดอุโมงค์เครือข่ายด้วยคำสั่ง `npx expo start --tunnel` เพื่อให้สามารถเชื่อมต่อข้ามเครือข่ายได้",
        ),
        ("B", "2) ข้อความแจ้งเตือน Text strings must be rendered within a Text component"),
        (
            "P",
            "สาเหตุของข้อผิดพลาดนี้เกิดจากการที่สถาปัตยกรรมของ React Native ไม่อนุญาตให้วางข้อความตัวอักษรไว้ภายในคอมโพเนนต์ `<View>` โดยตรงเหมือนการเขียนภาษา HTML บนเว็บเบราว์เซอร์ รวมถึงอาจเกิดจากการมีช่องว่างหรือเครื่องหมายวรรคตอนหลุดอยู่นอกแท็กในโครงสร้าง JSX แนวทางการแก้ไขคือตรวจสอบซอร์สโค้ดและครอบข้อความหรือตัวแปรสตริงทุกตำแหน่งที่ต้องการแสดงผลด้วยคอมโพเนนต์ `<Text>` เสมอ",
        ),
        ("B", "3) รายการข้อมูลใน FlatList ไม่แสดงผลหรือมีความสูงเป็นศูนย์เมื่อวางซ้อนในหน้าจอ"),
        (
            "P",
            "ปัญหานี้เกิดจากการที่คอนเทนเนอร์แม่ซึ่งครอบคอมโพเนนต์ `<FlatList>` อยู่ เช่น `<View>` หรือ `<SafeAreaView>` ไม่ได้กำหนดสัดส่วนการขยายพื้นที่หน้าจอ ทำให้พื้นที่แสดงผลยุบตัวเหลือศูนย์ แนวทางการแก้ไขคือต้องกำหนดคุณสมบัติสไตล์ `flex` ให้มีค่าเป็น `1` บนคอนเทนเนอร์หลักของหน้าจอเสมอ และหลีกเลี่ยงการนำ `<FlatList>` ไปวางซ้อนไว้ภายใน `<ScrollView>` ที่มีทิศทางการเลื่อนในแนวเดียวกัน",
        ),
        ("B", "4) การดึงข้อมูลจากฐานข้อมูล Supabase คืนค่าเป็นอาร์เรย์ว่างทั้งที่มีข้อมูลอยู่ในตาราง"),
        (
            "P",
            "สาเหตุหลักเกิดจากการที่ตารางข้อมูลในระบบ PostgreSQL บนแพลตฟอร์ม Supabase เปิดใช้งานกลไกรักษาความปลอดภัยระดับแถวหรือ Row Level Security (RLS) เอาไว้ แต่ผู้พัฒนายังไม่ได้สร้างนโยบายอนุญาตการเข้าถึงข้อมูล แนวทางการแก้ไขคือเข้าไปที่หน้าแดชบอร์ดของโครงการบนเว็บไซต์ Supabase เลือกเมนูการตั้งค่านโยบายของตารางนั้น แล้วเพิ่มนโยบายสำหรับคำสั่ง `SELECT` ให้สอดคล้องกับระดับสิทธิ์ของผู้ใช้งานที่ต้องการเปิดให้อ่านข้อมูล",
        ),
    ]

    for kind, txt in appendix_items:
        if kind == "H":
            write_formatted_para(
                doc35,
                txt,
                font_size=18,
                bold=True,
                align=WD_ALIGN_LEFT,
                first_indent_pt=0,
                space_before_pt=8,
                space_after_pt=4,
                keep_with_next=True,
            )
        elif kind == "B":
            write_formatted_para(
                doc35,
                txt,
                font_size=16,
                bold=True,
                align=WD_ALIGN_LEFT,
                first_indent_pt=42.55,
                space_before_pt=4,
                space_after_pt=2,
                keep_with_next=True,
            )
        else:
            write_formatted_para(
                doc35,
                txt,
                font_size=16,
                bold=False,
                align=WD_ALIGN_THAI_JUSTIFY,
                first_indent_pt=42.55,
                space_after_pt=3,
                sanitize_prose=(kind != "RAW"),
            )

    collapse_empty_paragraphs(doc35)
    configure_section_book_layout(doc35.Sections(1), mode="main")

    doc35.Content.LanguageID = WD_THAI
    doc35.Content.LanguageIDOther = WD_THAI
    doc35.Repaginate()
    pages35 = doc35.ComputeStatistics(2)
    doc35.SaveAs2(dst35, FileFormat=WD_FORMAT_DOCX)
    doc35.Close(0)
    print(f"Generated 35-Appendix.docx (Pages={pages35})")
finally:
    word.Quit()
