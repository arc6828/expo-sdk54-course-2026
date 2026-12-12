import glob
import json
import os
import re
import sys
import win32com.client
from common_docx import OUT_DIR, ROOT_DIR, TOC_JSON_PATH

sys.stdout.reconfigure(encoding="utf-8")
ch_dirs = sorted(glob.glob(os.path.join(ROOT_DIR, "course", "chapter-*")))

roman_map = {
    1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII",
    8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII", 13: "XIII",
}

# Section prefix where each chapter's conceptual diagram/structure resides
figure_target_sec = {
    1: "1.5",
    2: "2.3",
    3: "3.6",
    4: "4.2",
    5: "5.1",
    6: "6.1",
    7: "7.1",
    8: "8.3",
    9: "9.1",
    10: "10.1",
    11: "11.5",
    12: "12.1",
    13: "13.2",
}

word = win32com.client.Dispatch("Word.Application")
try:
    word.Visible = False
    word.DisplayAlerts = 0
except Exception:
    pass

wdActiveEndPageNumber = 3

toc_data = {}
tables_data = []
figures_rel_pages = {}

try:
    for ch_num in range(1, 14):
        plan_fnum = 6 + ch_num * 2
        chap_fnum = 7 + ch_num * 2
        roman = roman_map[ch_num]
        plan_fname = f"{plan_fnum:02d}-Plan-{roman}.docx"
        chap_fname = f"{chap_fnum:02d}-Chater-{roman}.docx"

        dp = word.Documents.Open(os.path.join(OUT_DIR, plan_fname), ReadOnly=True)
        dp.Repaginate()
        plan_pages = dp.ComputeStatistics(2)
        dp.Close(0)

        dc = word.Documents.Open(os.path.join(OUT_DIR, chap_fname), ReadOnly=True)
        dc.Repaginate()
        chap_pages = dc.ComputeStatistics(2)

        ch_info = {
            "plan_file": plan_fname,
            "plan_pages": plan_pages,
            "chap_file": chap_fname,
            "chap_pages": chap_pages,
            "sections": [],
            "summary_page": 1,
            "quiz_page": 1,
            "ref_page": 1,
        }

        target_sec_prefix = figure_target_sec[ch_num]
        fig_pg = 1

        for i in range(1, dc.Paragraphs.Count + 1):
            p = dc.Paragraphs(i)
            if p.Range.Information(12):
                continue
            txt = p.Range.Text.strip().replace("\r", "").replace("\x07", "")
            if not txt:
                continue
            pg = p.Range.Information(wdActiveEndPageNumber)
            fsize = p.Range.Font.Size
            if fsize == 18 or p.Style.NameLocal == "Heading 3":
                if re.match(rf"^{ch_num}\.\d+\s+", txt):
                    if "สรุปท้ายบทเรียน" in txt:
                        ch_info["summary_page"] = pg
                    else:
                        ch_info["sections"].append([txt, pg])
                        if txt.startswith(target_sec_prefix + " "):
                            fig_pg = pg
                elif txt in ("สรุปท้ายบทเรียน", "สรุป"):
                    ch_info["summary_page"] = pg
                elif txt in ("แบบฝึกหัด", "แบบฝึกหัดท้ายบทเรียน"):
                    ch_info["quiz_page"] = pg
                elif txt == "เอกสารอ้างอิง":
                    ch_info["ref_page"] = pg

            if txt.startswith(f"ตารางที่ {ch_num}."):
                m_t = re.match(rf"^ตารางที่\s+({ch_num}\.\d+)\s+(.*)$", txt)
                if m_t:
                    tables_data.append(
                        {
                            "num": m_t.group(1),
                            "title": m_t.group(2).strip(),
                            "rel_page": pg,
                            "ch_num": ch_num,
                        }
                    )

        figures_rel_pages[str(ch_num)] = fig_pg
        dc.Close(0)
        toc_data[str(ch_num)] = ch_info
        print(
            f"Ch {ch_num:02d}: PlanPages={plan_pages}, ChapPages={chap_pages}, "
            f"Secs={len(ch_info['sections'])}, SumPg={ch_info['summary_page']}, "
            f"QuizPg={ch_info['quiz_page']}, RefPg={ch_info['ref_page']}"
        )

    # Also measure 03-Intro2, 34-Reference, 35-Appendix
    extra_pages = {}
    for key, fname in [
        ("intro_pages", "03-Intro2.docx"),
        ("ref_doc_pages", "34-Reference.docx"),
        ("app_doc_pages", "35-Appendix.docx"),
    ]:
        p_full = os.path.join(OUT_DIR, fname)
        if os.path.exists(p_full):
            d_tmp = word.Documents.Open(p_full, ReadOnly=True)
            d_tmp.Repaginate()
            extra_pages[key] = d_tmp.ComputeStatistics(2)
            d_tmp.Close(0)
        else:
            extra_pages[key] = 1
finally:
    word.Quit()

payload = {
    "toc": toc_data,
    "tables": tables_data,
    "figures_rel_pages": figures_rel_pages,
    **extra_pages,
}
with open(TOC_JSON_PATH, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print("Saved:", TOC_JSON_PATH)
