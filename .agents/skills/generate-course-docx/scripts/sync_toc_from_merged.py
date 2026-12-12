import json
import os
import re
import sys
import win32com.client
from common_docx import OUT_DIR, TOC_JSON_PATH

sys.stdout.reconfigure(encoding="utf-8")

figure_target_sec = {
    1: "1.5", 2: "2.3", 3: "3.6", 4: "4.2", 5: "5.1",
    6: "6.1", 7: "7.1", 8: "8.3", 9: "9.1", 10: "10.1",
    11: "11.5", 12: "12.1", 13: "13.2",
}

with open(TOC_JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

word = win32com.client.Dispatch("Word.Application")
try:
    word.Visible = False
    word.DisplayAlerts = 0
except Exception:
    pass

wdActiveEndAdjustedPageNumber = 1

try:
    merged_path = os.path.join(OUT_DIR, "00-All-Merged.docx")
    doc = word.Documents.Open(merged_path, ReadOnly=True)
    doc.Fields.Update()
    doc.Repaginate()

    exact_plan_start = {}
    exact_chap_start = {}
    exact_bib_start = None
    exact_app_start = None

    # Walk sections to locate exact adjusted page number of each Plan, Chapter, Bibliography, Appendix
    for s_idx in range(1, doc.Sections.Count + 1):
        sec = doc.Sections(s_idx)
        first_txt = sec.Range.Paragraphs(1).Range.Text.strip().replace("\r", "").replace("\x07", "")
        if not first_txt:
            continue
        adj_pg = sec.Range.Characters(1).Information(wdActiveEndAdjustedPageNumber)

        m_plan = re.match(r"^แผนบริหารการสอนประจำบทที่\s+(\d+)$", first_txt)
        if m_plan:
            ch = int(m_plan.group(1))
            exact_plan_start[ch] = adj_pg
            continue

        m_chap = re.match(r"^บทที่\s+(\d+)$", first_txt)
        if m_chap:
            ch = int(m_chap.group(1))
            exact_chap_start[ch] = adj_pg
            ch_info = data["toc"][str(ch)]
            new_secs = []
            target_pref = figure_target_sec[ch]
            fig_rel = 1

            sec_paras = sec.Range.Paragraphs
            for pi in range(1, sec_paras.Count + 1):
                p = sec_paras(pi)
                if p.Range.Information(12):
                    continue
                txt = p.Range.Text.strip().replace("\r", "").replace("\x07", "")
                if not txt:
                    continue
                p_adj = p.Range.Information(wdActiveEndAdjustedPageNumber)
                rel_pg = p_adj - adj_pg + 1
                fsize = p.Range.Font.Size
                if fsize == 18:
                    if re.match(rf"^{ch}\.\d+\s+", txt):
                        new_secs.append([txt, rel_pg])
                        if txt.startswith(target_pref + " "):
                            fig_rel = rel_pg
                    elif txt in ("สรุปท้ายบทเรียน", "สรุป"):
                        ch_info["summary_page"] = rel_pg
                    elif txt in ("แบบฝึกหัด", "แบบฝึกหัดท้ายบทเรียน"):
                        ch_info["quiz_page"] = rel_pg
                    elif txt == "เอกสารอ้างอิง":
                        ch_info["ref_page"] = rel_pg
                if txt.startswith(f"ตารางที่ {ch}."):
                    m_t = re.match(rf"^ตารางที่\s+({ch}\.\d+)\s+(.*)$", txt)
                    if m_t:
                        for t_obj in data["tables"]:
                            if t_obj["num"] == m_t.group(1):
                                t_obj["rel_page"] = rel_pg

            ch_info["sections"] = new_secs
            data["figures_rel_pages"][str(ch)] = fig_rel
            continue

        if first_txt == "บรรณานุกรม" and exact_bib_start is None:
            exact_bib_start = adj_pg
        elif first_txt == "ภาคผนวก" and exact_app_start is None:
            exact_app_start = adj_pg

    doc.Close(0)
finally:
    word.Quit()

data["exact_merged"] = {
    "plan_start": {str(k): v for k, v in exact_plan_start.items()},
    "chap_start": {str(k): v for k, v in exact_chap_start.items()},
    "bib_start": exact_bib_start,
    "app_start": exact_app_start,
}

with open(TOC_JSON_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Synced exact merged page numbers:")
print("  Plans  :", exact_plan_start)
print("  Chaps  :", exact_chap_start)
print("  Bib/App:", exact_bib_start, exact_app_start)
