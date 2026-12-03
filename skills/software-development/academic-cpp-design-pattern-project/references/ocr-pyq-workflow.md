# OCR-Based PYQ Extraction Workflow

## Overview
Process for extracting end-term OOAD questions from scanned PDF exam papers.

## Tools
- **pymupdf (fitz)** - Text extraction from text-based PDFs
- **pdf2image + tesseract** - OCR for image-based/scanned PDFs
- **python3** - Processing pipeline

## Pipeline

### 1. Identify PDF Type
```bash
# Check if PDF has extractable text
python3 -c "import fitz; doc=fitz.open('file.pdf'); print(sum(len(p.get_text()) for p in doc))"
```
- >100 chars/page → text-based (use fitz)
- ~0 chars/page → image-based (use OCR)

### 2. Text Extraction (Text-based PDFs)
```python
import fitz
doc = fitz.open('paper.pdf')
for i, page in enumerate(doc):
    text = page.get_text()
    if any(kw in text.upper() for kw in ['OOAD', 'OBJECT', 'UML', 'PATTERN', ...]):
        print(f'Page {i+1}: OOAD content')
```

### 3. OCR Pipeline (Image-based PDFs)
```python
from pdf2image import convert_from_path
import pytesseract

images = convert_from_path('paper.pdf', dpi=200)
for i, img in enumerate(images):
    text = pytesseract.image_to_string(img)
    if any(kw in text.upper() for kw in OOAD_KEYWORDS):
        print(f'Page {i+1}: OOAD content')
```

### 4. Filter End-Term Only
- Search for: "End-Term", "End-Semester", "End Semester"
- Exclude: "Mid-Term", "Mid Semester", "Mid-Term"
- Year range: 2023-2026

### 5. Topic Classification
Map each question to:
- C++ Fundamentals
- Classes & Memory
- Inheritance & Access Control
- Polymorphism & Virtual Functions
- Operator Overloading & Type Conversions
- Templates, STL & Exception Handling
- UML Diagrams (Class, Use Case, Sequence, Activity, State, Communication, Deployment)
- Design Patterns (Creational, Structural, Behavioral)
- GRASP Principles
- SOLID Principles
- Use Case Modeling & Activity Diagrams
- Sequence & Communication Diagrams
- Class Relationships
- Code Analysis & Error Detection
- Miscellaneous

## Output Format
Markdown tables with columns: Year, Exam, Question, Marks

## Installation
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr libtesseract-dev poppler-utils
pip install pymupdf pdf2image pytesseract --break-system-packages
```

## Verification
- Cross-check extracted questions against known paper count
- Verify topic classification accuracy
- Ensure midterm questions excluded
- Verify year range correct

## Pitfalls
- **Low OCR accuracy on handwriting** → Use higher DPI (300), preprocess images
- **Mixed PDFs** → Process each page with appropriate method
- **False positives** → Refine keyword list
- **Year detection** → Check exam date in header/footer

## References
- Tesseract: https://github.com/tesseract-ocr/tesseract
- pdf2image: https://github.com/Belval/pdf2image
- PyMuPDF: https://pymupdf.readthedocs.io/