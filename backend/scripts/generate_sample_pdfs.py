"""
Generates real, uploadable sample PDF files from the plain-text sources in
data/sample_documents/*.txt, so the Document Intelligence demo has actual
PDFs to drag-and-drop rather than placeholder text.

Run:  python scripts/generate_sample_pdfs.py
"""
import os
import glob
import fitz  # PyMuPDF

SRC_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_documents")
SRC_DIR = os.path.abspath(SRC_DIR)


def txt_to_pdf(txt_path: str, pdf_path: str):
    with open(txt_path, "r", encoding="utf-8") as f:
        text = f.read()

    doc = fitz.open()
    page = doc.new_page()
    rect = fitz.Rect(50, 50, page.rect.width - 50, page.rect.height - 50)
    page.insert_textbox(rect, text, fontsize=10, fontname="helv")
    doc.save(pdf_path)
    doc.close()


def main():
    txt_files = glob.glob(os.path.join(SRC_DIR, "*.txt"))
    if not txt_files:
        print("No .txt sample documents found in", SRC_DIR)
        return
    for txt_path in txt_files:
        pdf_path = txt_path.replace(".txt", ".pdf")
        txt_to_pdf(txt_path, pdf_path)
        print(f"Generated {os.path.basename(pdf_path)}")


if __name__ == "__main__":
    main()
