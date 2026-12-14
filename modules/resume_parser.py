"""
modules/resume_parser.py
Handles PDF and DOCX resume text extraction.
"""
import io
import PyPDF2
import docx


def extract_pdf(file_obj) -> str:
    """Extract text from a PDF file object (BytesIO or Streamlit UploadedFile)."""
    text = ""
    try:
        if hasattr(file_obj, "read"):
            data = file_obj.read()
            file_obj.seek(0)
        else:
            data = file_obj

        reader = PyPDF2.PdfReader(io.BytesIO(data))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        text = f"[PDF extraction error: {e}]"
    return text.strip()


def extract_docx(file_obj) -> str:
    """Extract text from a DOCX file object."""
    text = ""
    try:
        if hasattr(file_obj, "read"):
            data = file_obj.read()
            file_obj.seek(0)
        else:
            data = file_obj

        doc = docx.Document(io.BytesIO(data))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        text = "\n".join(paragraphs)
    except Exception as e:
        text = f"[DOCX extraction error: {e}]"
    return text.strip()


def parse_resume(uploaded_file) -> str:
    """Auto-detect format and extract text."""
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        return extract_pdf(uploaded_file)
    elif name.endswith(".docx") or name.endswith(".doc"):
        return extract_docx(uploaded_file)
    else:
        return "[Unsupported format. Please upload PDF or DOCX.]"