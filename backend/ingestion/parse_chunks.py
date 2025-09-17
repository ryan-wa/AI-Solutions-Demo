# moved from root parse_chunks.py without changes
import os, re, hashlib, datetime as dt
from typing import List, Dict, Tuple
import fitz  # PyMuPDF
try:
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base")
    def est_tokens(s: str) -> int: return len(enc.encode(s))
except Exception:
    def est_tokens(s: str) -> int: return max(1, len(s) // 4)

DISCARD_PAGE_PAT = re.compile(
    r"(DISCLAIMER\s*&\s*DISCLOSURES|Investment\s+Rating\s+Criteria|Recommendation\s+Summary)",
    re.I
)
CHART_HEADING_PAT = re.compile(r"^(figure|chart|graph)\b", re.I)

SECTION_PATTERNS = [
    ("result_update_header", r"^(q\d+(?:fy|cy)\d{2}\s+result\s+update|company\s+update|initiating\s+coverage)\b", "prose"),
    ("key_changes",          r"^key\s+changes\b", "prose"),
    ("summary_thesis",       r"^(summary|executive\s+summary|investment\s+rationale|thesis)\b", "prose"),
    ("key_concall_highlights", r"^key\s+concall\s+highlights?\b", "prose"),
    ("outlook_valuation",    r"^(outlook\s*(?:&|and)?\s*valuation|valuation\s*(?:&|and)?\s*outlook|valuation|outlook)\b", "prose"),
    ("capex_plans",          r"^capex\s+plans?\b", "prose"),
    ("orderbook_inflow",     r"^order\s*(book|intake|inflow)\b", "prose"),
    ("quarterly_financials", r"^quarterly\s+financials(?:\s*\((?:standalone|consolidated)\))?\b", "table"),
    ("pl_account",           r"^(profit\s*(?:&|and)\s*loss(\s*account)?|p\s*&\s*l)\b", "table"),
    ("balance_sheet",        r"^balance\s+sheet\b", "table"),
    ("cash_flow",            r"^cash\s*flow\b", "table"),
    ("ratios",               r"^ratios\b", "table"),
    ("change_in_estimates",  r"^change\s+in\s+estimates?\b", "table"),
    ("company_data",         r"^company\s+data\b", "table"),
    ("valuation_table",      r"^valuation\s*$", "table"),
]

SECTION_PAT = re.compile("|".join(pattern for _, pattern, _ in SECTION_PATTERNS), re.I)

TARGET_TOKENS = 900
MIN_CHUNK_TOKENS = 150

def clean_text(s: str) -> str:
    s = s.replace("\r", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()

def is_probable_heading(line: str) -> bool:
    L = line.strip()
    if len(L) == 0 or len(L) > 90: return False
    caps_ratio = sum(c.isupper() for c in L if c.isalpha()) / max(1, sum(c.isalpha() for c in L))
    return caps_ratio > 0.7 or bool(SECTION_PAT.search(L))

def page_text(doc, pageno: int) -> str:
    return doc.load_page(pageno).get_text("text")

def derive_meta_from_p1(p1_text: str) -> Tuple[str, str, str, str]:
    lines = [l.strip() for l in p1_text.splitlines() if l.strip()]
    company = next((l for l in lines if not re.search(r"(Retail Equity Research|Q\dFY\d\d|Result Update)", l, re.I)), lines[0])
    m = re.search(r"(\d{1,2}[-/ ](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[-/ ]\d{2,4}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})", p1_text, re.I)
    report_date = m.group(1) if m else None
    try:
        if report_date and re.search(r"[A-Za-z]", report_date):
            report_date = dt.datetime.strptime(report_date.replace(" ", "-")[:11], "%d-%b-%Y").date().isoformat()
        elif report_date:
            sep = "-" if "-" in report_date else "/"
            d, m_, y = report_date.split(sep)
            if len(y) == 2: y = "20"+y
            report_date = dt.date(int(y), int(m_), int(d)).isoformat()
    except Exception:
        report_date = None
    mm = re.search(r"(?:Bloomberg\s+Code|NSE\s*Code|BSE\s*Code)\s*[:\-]\s*([A-Z0-9:.-]+)", p1_text, re.I)
    ticker = mm.group(1) if mm else None
    publisher = "GEOJIT" if "Geojit" in p1_text else "UNKNOWN"
    return company, ticker, report_date, publisher

def make_doc_id(company: str, report_date: str, publisher: str) -> str:
    def norm(s): return re.sub(r"[^A-Z0-9]+", "_", s.upper()).strip("_")
    c = norm(company or "UNKNOWN"); d = (report_date or "UNKNOWN"); p = norm(publisher or "UNKNOWN")
    return f"{c}_{d}_{p}"

def split_paragraphs(page_txt: str) -> List[str]:
    pieces = [p.strip() for p in page_txt.split("\n\n") if p.strip()]
    return [p for p in pieces if len(p) > 10]

def pdf_to_chunk_records(path: str) -> Tuple[List[Dict], Dict]:
    doc = fitz.open(path)
    p1 = page_text(doc, 0)
    company, ticker, report_date, publisher = derive_meta_from_p1(p1)
    doc_id = make_doc_id(company, report_date, publisher)
    records: List[Dict] = []
    current_section = None
    buf: List[str] = []
    buf_pages: List[int] = []
    buf_tokens = 0
    def flush():
        nonlocal buf, buf_pages, buf_tokens
        if not buf: return
        text = "\n\n".join(buf).strip()
        if est_tokens(text) < MIN_CHUNK_TOKENS:
            if records:
                records[-1]["text"] += "\n\n" + text
                records[-1]["page_end"] = buf_pages[-1]
                return
        chunk_idx = len(records)
        rec = {
            "chunk_id": f"{doc_id}#p{buf_pages[0]:03d}-{chunk_idx:03d}",
            "doc_id": doc_id,
            "company": company,
            "ticker": ticker,
            "page_start": buf_pages[0],
            "page_end": buf_pages[-1],
            "section": current_section,
            "text": text,
            "metadata": {
                "report_date": report_date,
                "publisher": publisher,
                "source_path": path
            }
        }
        records.append(rec)
        buf, buf_pages, buf_tokens = [], [], 0
    for i in range(doc.page_count):
        txt_raw = page_text(doc, i)
        if DISCARD_PAGE_PAT.search(txt_raw[:600]):
            continue
        txt = clean_text(txt_raw)
        paras = split_paragraphs(txt)
        for p in paras:
            lines = [l for l in p.split("\n") if l.strip()]
            if len(lines) == 1 and (is_probable_heading(lines[0]) or SECTION_PAT.search(lines[0])):
                h = lines[0].strip()
                if CHART_HEADING_PAT.search(h):
                    continue
                current_section = h
                continue
            t = p.strip()
            if not t or len(t) < 30:
                continue
            tok = est_tokens(t)
            if buf_tokens + tok > TARGET_TOKENS and buf:
                flush()
            buf.append(t); buf_pages.append(i+1); buf_tokens += tok
    flush()
    meta = {"doc_id": doc_id, "company": company, "ticker": ticker, "report_date": report_date, "publisher": publisher, "pages": doc.page_count}
    return records, meta

def folder_to_records(folder: str) -> List[Dict]:
    allrecs = []
    for fn in os.listdir(folder):
        if not fn.lower().endswith(".pdf"): continue
        path = os.path.join(folder, fn)
        recs, _ = pdf_to_chunk_records(path)
        allrecs.extend(recs)
    return allrecs

if __name__ == "__main__":
    import json
    recs = folder_to_records("data/docs")
    print(json.dumps(recs[:3], indent=2)[:2000])


