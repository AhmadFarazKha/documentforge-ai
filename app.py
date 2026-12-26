"""DocumentForge AI — colorful Streamlit PDF studio by Ahmad Faraz Khan.
Run: streamlit run app.py   (free, offline; files never leave your machine)"""
import streamlit as st
from documentforge import pdf_ops as ops
from documentforge.i18n import LABELS, LANGS

st.set_page_config(page_title="DocumentForge AI", page_icon="📄", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#e0f2fe 0%,#fdf2f8 55%,#ecfdf5 100%)}
.hero{background:linear-gradient(90deg,#2563eb,#7c3aed,#db2777,#f97316);color:#fff;
 padding:26px;border-radius:20px;box-shadow:0 10px 30px rgba(124,58,237,.35)}
.hero h1{margin:0;font-size:42px}.hero p{margin:6px 0 0;font-size:17px}
.card{background:#fff;border-radius:16px;padding:16px;box-shadow:0 4px 16px rgba(0,0,0,.08)}
.stButton>button{background:linear-gradient(90deg,#2563eb,#db2777);color:#fff;border:0;
 border-radius:12px;font-weight:700;padding:10px 22px}
</style>""", unsafe_allow_html=True)

lang_name = st.selectbox("🌐 Language / زبان / اللغة / 语言", list(LANGS))
L = LABELS[LANGS[lang_name]]
st.markdown(f'<div class="hero"><h1>📄 {L["title"]}</h1><p>{L["sub"]}</p>'
            f'<p><b>{L["created"]}</b> · $0 · Offline · MIT</p></div>', unsafe_allow_html=True)

files = st.file_uploader(L["upload"], type=["pdf"], accept_multiple_files=True)
if not files:
    st.info("⬆ " + L["upload"])
    if st.button("▶ Demo PDF"):
        demo = ops.make_sample_pdf("DocumentForge Demo",
            ["Invoice  No  Amount", "A-101  Clinic  5000", "A-102  Pharmacy  2500",
             "Secret term: CONFIDENTIAL-123"])
        st.download_button(L["download"], demo, "demo.pdf", "application/pdf")
    st.stop()

pdfs = {f.name: f.getvalue() for f in files}
for name, data in pdfs.items():
    i = ops.info(data)
    st.markdown(f'<div class="card"><b>{name}</b> · {i.pages} pages · '
                f'{i.text_chars} text chars · {len(data)//1024} KB</div>', unsafe_allow_html=True)

first = next(iter(pdfs.values()))
tab = st.tabs([L["merge"], L["split"], L["rotate"], L["watermark"], L["extract"],
               L["tables"], L["redact"], L["compress"], L["batch"]])
with tab[0]:
    if st.button(L["merge"]):
        st.download_button(L["download"], ops.merge(list(pdfs.values())), "merged.pdf", "application/pdf")
with tab[1]:
    pages = st.text_input("Pages e.g. 1,3-5", "1")
    if st.button(L["split"]):
        nums = []
        for part in pages.split(","):
            part = part.strip()
            if "-" in part:
                a, b = part.split("-"); nums += list(range(int(a), int(b)+1))
            elif part: nums.append(int(part))
        st.download_button(L["download"], ops.split(first, nums), "split.pdf", "application/pdf")
    st.download_button("ZIP all pages", ops.split_all_zip(first), "pages.zip", "application/zip")
with tab[2]:
    deg = st.selectbox("°", [90, 180, 270])
    if st.button(L["rotate"]):
        st.download_button(L["download"], ops.rotate(first, deg), "rotated.pdf", "application/pdf")
with tab[3]:
    wm = st.text_input(L["watermark"], "Ahmad Faraz Khan")
    if st.button(L["watermark"]):
        st.download_button(L["download"], ops.watermark(first, wm), "watermarked.pdf", "application/pdf")
with tab[4]:
    for i, t in enumerate(ops.extract_text(first), 1):
        st.text_area(f"Page {i}", t, height=140)
    term = st.text_input("Search")
    if term: st.write(ops.search(first, term))
with tab[5]:
    for rows in ops.extract_tables(first): st.table(rows)
with tab[6]:
    terms = st.text_input(L["redact"], "CONFIDENTIAL")
    if st.button(L["redact"]):
        st.download_button(L["download"], ops.redact(first, [t.strip() for t in terms.split(",")]),
                           "redacted.pdf", "application/pdf")
with tab[7]:
    out = ops.compress(first)
    st.write(f"{len(first)//1024} KB → {len(out)//1024} KB")
    st.download_button(L["download"], out, "compressed.pdf", "application/pdf")
with tab[8]:
    wm2 = st.text_input(L["batch"], "DRAFT")
    if st.button(L["batch"]):
        st.download_button(L["download"], ops.batch_watermark(pdfs, wm2), "batch.zip", "application/zip")
st.caption(L["created"] + " · github.com/AhmadFarazKha")
