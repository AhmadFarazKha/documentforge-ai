# 📄 DocumentForge AI — Free Streamlit PDF Studio

**Created by Ahmad Faraz Khan** · Senior Full-Stack AI Engineer · Islamabad

A state-of-the-art, colorful Streamlit studio that replaces basic PDF editors:
merge, split, rotate, watermark, extract text/tables, search, redact, compress,
batch-watermark to ZIP — **free, offline, files never leave your machine.**

> اردو خلاصہ: مفت PDF اسٹوڈیو — جوڑیں، الگ کریں، واٹر مارک لگائیں، متن اور جدول نکالیں، حساس الفاظ چھپائیں۔ انٹرنیٹ کے بغیر، فائلیں آپ کے پاس رہتی ہیں۔
> Simple summary: assign your PDFs; DocumentForge merges, splits, stamps, extracts and redacts them in seconds — no sign-up, no upload, no bill.

![DocumentForge real run results](outputs/documentforge_results.png)

## Why this beats the old editor
| Weakness of basic editors | DocumentForge |
|---|---|
| One tool, plain UI | 9 tools, gradient hero, cards, tabs |
| English only | English / اردو / العربية / 中文 selector |
| Upload to a server | 100% local, offline, privacy-first |
| No proof | 10/10 tests, measured demo below |

Distinct from InvoiceLens (invoice extraction) — this is a general document studio.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
Deploy free on Streamlit Community Cloud from this repo.

## Measured demo (this machine)
2 PDFs merged → watermarked → redacted: **2 pages, 2 tables extracted,
2 search hits, 3 KB output, 0.04 s**. Tests: **10/10 pass**.

## Revenue / fame path (zero spend first)
Free Streamlit Cloud showcase → Fiverr/Upwork Document-AI gigs proof →
premium batch/API setup service for clinics, pharmacies, offices.

## Honest limits
Table extraction is heuristic (layout lines); redaction covers matching lines
visually and strips metadata — for legal-grade redaction verify before sharing.
OCR for scanned PDFs is roadmap (optional Tesseract), labelled, not claimed.

MIT License · github.com/AhmadFarazKha
