import sys, os, zipfile, io
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from documentforge import pdf_ops as ops
from documentforge.i18n import LABELS

def sample():
    return ops.make_sample_pdf("Demo", ["Invoice  No  Amount","A-101  Clinic  5000","Secret CONFIDENTIAL-123"])

def test_info():
    i = ops.info(sample()); assert i.pages == 1 and i.text_chars > 20
def test_merge_split():
    a, b = sample(), sample()
    assert ops.info(ops.merge([a,b])).pages == 2
    assert ops.info(ops.split(ops.merge([a,b]), [2])).pages == 1
def test_split_zip():
    z = zipfile.ZipFile(io.BytesIO(ops.split_all_zip(ops.merge([sample(),sample()]))))
    assert len(z.namelist()) == 2
def test_rotate():
    assert ops.info(ops.rotate(sample(), 90)).pages == 1
def test_watermark_extract_search():
    out = ops.watermark(sample(), "DRAFT")
    assert "DRAFT" in ops.extract_text(out)[0]
    assert ops.search(sample(), "Clinic")
def test_tables():
    assert ops.extract_tables(sample())
def test_redact_metadata():
    out = ops.redact(sample(), ["CONFIDENTIAL"])
    assert ops.info(out).title.startswith("Redacted")
def test_compress_batch():
    assert ops.compress(sample())
    z = zipfile.ZipFile(io.BytesIO(ops.batch_watermark({"a.pdf":sample()}, "X")))
    assert z.namelist() == ["a.pdf"]
def test_i18n_complete():
    keys = set(LABELS["en"])
    for lang in ("ur","ar","zh"): assert set(LABELS[lang]) == keys
def test_metadata():
    out = ops.set_metadata(sample(), "T", "Ahmad Faraz Khan")
    assert ops.info(out).author == "Ahmad Faraz Khan"
