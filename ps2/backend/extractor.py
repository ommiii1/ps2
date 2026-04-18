"""
PDF Text Extraction Module
Converts PDF documents to clean text, removing references, citations, and equations.
"""

import re
import fitz  # PyMuPDF


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract raw text from PDF bytes using PyMuPDF."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    full_text = []
    for page in doc:
        full_text.append(page.get_text("text"))
    doc.close()
    return "\n".join(full_text)


def clean_text(raw_text: str) -> str:
    """
    Clean extracted text by removing:
    - Reference sections
    - In-text citations like [1], (Author, 2020)
    - Equations / math symbols
    - Excessive whitespace
    - Page numbers and headers/footers
    """
    text = raw_text

    # ── Remove reference / bibliography section ──
    ref_patterns = [
        r'(?i)\n\s*references\s*\n.*',
        r'(?i)\n\s*bibliography\s*\n.*',
        r'(?i)\n\s*works\s+cited\s*\n.*',
    ]
    for pat in ref_patterns:
        text = re.split(pat, text, maxsplit=1)[0]

    # ── Remove in-text citations ──
    text = re.sub(r'\[\d+(?:,\s*\d+)*\]', '', text)           # [1], [1,2,3]
    text = re.sub(r'\[\d+\s*-\s*\d+\]', '', text)             # [1-5]
    text = re.sub(r'\((?:[A-Z][a-z]+(?:\s+(?:et\s+al\.?|and|&)\s+[A-Z][a-z]+)?'
                  r',?\s*\d{4}(?:;\s*[A-Z][a-z]+(?:\s+(?:et\s+al\.?|and|&)'
                  r'\s+[A-Z][a-z]+)?,?\s*\d{4})*)\)', '', text)  # (Author, 2020)

    # ── Remove equations / math blocks ──
    text = re.sub(r'\$[^$]+\$', '', text)                      # LaTeX inline $...$
    text = re.sub(r'\\\[.*?\\\]', '', text, flags=re.DOTALL)   # LaTeX display \[...\]
    text = re.sub(r'\\begin\{equation\}.*?\\end\{equation\}', '', text, flags=re.DOTALL)
    text = re.sub(r'[∑∏∫∂∇√∞≈≠≤≥±×÷αβγδεζηθικλμνξπρσςτυφχψω]+', ' ', text)

    # ── Remove page numbers (standalone numbers on a line) ──
    text = re.sub(r'^\s*\d{1,3}\s*$', '', text, flags=re.MULTILINE)

    # ── Remove URLs ──
    text = re.sub(r'https?://\S+', '', text)

    # ── Remove figure/table captions ──
    text = re.sub(r'(?i)(?:figure|fig\.|table)\s*\d+[.:]\s*[^\n]*', '', text)

    # ── Normalize whitespace ──
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = text.strip()

    return text


def pdf_to_clean_text(pdf_bytes: bytes) -> str:
    """Full pipeline: PDF bytes → clean text."""
    raw = extract_text_from_pdf(pdf_bytes)
    return clean_text(raw)
