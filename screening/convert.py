"""Convert a folder of PDFs to plain text for screening, using Docling.

Usage:  python screening/convert.py PDF_FOLDER TEXT_FOLDER

Each PDF becomes TEXT_FOLDER/<name>.txt. OCR is off, so scanned PDFs
come out empty: the log flags them. The reference list is cut, and the
text is capped at MAX_CHARS so it fits the model's context window.
"""
import json, re, sys, time
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

MAX_CHARS = 40000
REFS = re.compile(r"\n#+\s*(References|REFERENCES|Bibliography|Works Cited)\b")


def clean(md: str) -> str:
    md = md.replace("<!-- image -->", "")
    m = REFS.search(md)
    return (md[: m.start()] if m else md)[:MAX_CHARS]


def main(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    opt = PdfPipelineOptions()
    opt.do_ocr = False
    conv = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opt)})
    log = []
    for pdf in sorted(src.glob("*.pdf")):
        out = dst / f"{pdf.stem}.txt"
        if out.exists():
            continue
        t = time.time()
        try:
            text = clean(conv.convert(str(pdf)).document.export_to_markdown())
            out.write_text(text, encoding="utf-8")
            status = "ok" if len(text) > 2000 else "too little text (scanned PDF?)"
        except Exception as e:  # keep going; one bad PDF should not stop the batch
            status, text = f"error: {e!r}"[:300], ""
        log.append({"file": pdf.name, "status": status, "chars": len(text), "sec": round(time.time() - t, 1)})
        print(log[-1], flush=True)
    (dst / "convert_log.json").write_text(json.dumps(log, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
