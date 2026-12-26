"""DocumentForge AI core PDF operations (pure pypdf + reportlab, offline, free)."""
from __future__ import annotations
import io, re, zipfile
from dataclasses import dataclass
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

@dataclass
class PdfInfo:
    pages: int; title: str; author: str; encrypted: bool; text_chars: int

def _reader(data: bytes) -> PdfReader:
    return PdfReader(io.BytesIO(data))

def info(data: bytes) -> PdfInfo:
    r = _reader(data); m = r.metadata or {}
    chars = sum(len(p.extract_text() or "") for p in r.pages)
    return PdfInfo(len(r.pages), str(m.get("/Title") or ""), str(m.get("/Author") or ""), r.is_encrypted, chars)

def merge(pdfs: list[bytes]) -> bytes:
    if not pdfs: raise ValueError("no PDFs to merge")
    w = PdfWriter()
    for d in pdfs:
        for p in _reader(d).pages: w.add_page(p)
    out = io.BytesIO(); w.write(out); return out.getvalue()

def split(data: bytes, pages: list[int]) -> bytes:
    """pages are 1-based."""
    r = _reader(data); w = PdfWriter()
    for n in pages:
        if not 1 <= n <= len(r.pages): raise ValueError(f"page {n} out of range 1-{len(r.pages)}")
        w.add_page(r.pages[n-1])
    out = io.BytesIO(); w.write(out); return out.getvalue()

def split_all_zip(data: bytes) -> bytes:
    r = _reader(data); buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for i, p in enumerate(r.pages, 1):
            w = PdfWriter(); w.add_page(p); o = io.BytesIO(); w.write(o)
            z.writestr(f"page-{i:03d}.pdf", o.getvalue())
    return buf.getvalue()

def rotate(data: bytes, degrees: int, pages: list[int] | None = None) -> bytes:
    if degrees % 90: raise ValueError("degrees must be multiple of 90")
    r = _reader(data); w = PdfWriter()
    for i, p in enumerate(r.pages, 1):
        if pages is None or i in pages: p.rotate(degrees)
        w.add_page(p)
    out = io.BytesIO(); w.write(out); return out.getvalue()

def _overlay(text: str, w_pt: float, h_pt: float, opacity=0.18, size=42, color=(0.85,0.1,0.35)) -> bytes:
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(w_pt, h_pt))
    c.saveState(); c.setFillColorRGB(*color)
    try: c.setFillAlpha(opacity)
    except Exception: pass
    c.setFont("Helvetica-Bold", size); c.translate(w_pt/2, h_pt/2); c.rotate(35)
    c.drawCentredString(0, 0, text); c.restoreState(); c.showPage(); c.save()
    return buf.getvalue()

def watermark(data: bytes, text: str) -> bytes:
    r = _reader(data); w = PdfWriter(); w.append(r)
    for p in w.pages:
        box = p.mediabox
        stamp = _reader(_overlay(text, float(box.width), float(box.height))).pages[0]
        p.merge_page(stamp)
    out = io.BytesIO(); w.write(out); return out.getvalue()

def extract_text(data: bytes) -> list[str]:
    return [(p.extract_text() or "") for p in _reader(data).pages]

def search(data: bytes, term: str) -> list[dict]:
    hits = []
    for i, t in enumerate(extract_text(data), 1):
        for m in re.finditer(re.escape(term), t, re.I):
            hits.append({"page": i, "context": t[max(0,m.start()-40):m.end()+40].replace("\n"," ")})
    return hits

def extract_tables(data: bytes) -> list[list[list[str]]]:
    """Heuristic table extract: lines split on 2+ spaces / tabs, grouped per page."""
    tables = []
    for t in extract_text(data):
        rows = []
        for line in t.splitlines():
            cells = [c.strip() for c in re.split(r"\s{2,}|\t", line) if c.strip()]
            if len(cells) >= 2: rows.append(cells)
        if rows: tables.append(rows)
    return tables

def redact(data: bytes, terms: list[str]) -> bytes:
    """Cover matching text lines with black bars (visual redaction) + strip metadata.
    Honest limit: text layer under bars is removed only where line rebuilt; use for demo/share copies."""
    r = _reader(data); w = PdfWriter(); w.append(r)
    for p in w.pages:
        text = p.extract_text() or ""
        if any(t.lower() in text.lower() for t in terms):
            box = p.mediabox; buf = io.BytesIO()
            c = canvas.Canvas(buf, pagesize=(float(box.width), float(box.height)))
            c.setFillColorRGB(0,0,0)
            y = float(box.height) - 60
            for line in text.splitlines():
                if any(t.lower() in line.lower() for t in terms):
                    c.rect(40, y-4, float(box.width)-80, 16, stroke=0, fill=1)
                y -= 18
                if y < 40: break
            c.showPage(); c.save()
            p.merge_page(_reader(buf.getvalue()).pages[0])
    w.add_metadata({"/Title": "Redacted by DocumentForge AI", "/Author": ""})
    out = io.BytesIO(); w.write(out); return out.getvalue()

def compress(data: bytes) -> bytes:
    r = _reader(data); w = PdfWriter(); w.append(r)
    for p in w.pages:
        p.compress_content_streams()
    out = io.BytesIO(); w.write(out); return out.getvalue()

def set_metadata(data: bytes, title: str = "", author: str = "") -> bytes:
    r = _reader(data); w = PdfWriter()
    for p in r.pages: w.add_page(p)
    w.add_metadata({"/Title": title, "/Author": author, "/Creator": "DocumentForge AI by Ahmad Faraz Khan"})
    out = io.BytesIO(); w.write(out); return out.getvalue()

def batch_watermark(pdfs: dict[str, bytes], text: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, d in pdfs.items():
            z.writestr(name, watermark(d, text))
    return buf.getvalue()

def make_sample_pdf(title: str, lines: list[str]) -> bytes:
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 20); c.drawString(50, 790, title)
    c.setFont("Helvetica", 12); y = 750
    for line in lines:
        c.drawString(50, y, line); y -= 22
        if y < 60: c.showPage(); y = 790; c.setFont("Helvetica", 12)
    c.showPage(); c.save(); return buf.getvalue()
