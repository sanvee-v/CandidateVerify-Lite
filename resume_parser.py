import io
from fastapi import UploadFile


async def extract_skills_from_pdf(resume: UploadFile) -> str:
    """Extract text from uploaded PDF using pdfplumber (with PyPDF2 fallback)."""
    contents = await resume.read()
    text = ""

    try:
        import pdfplumber

        with pdfplumber.open(io.BytesIO(contents)) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    except ImportError:
        import PyPDF2

        reader = PyPDF2.PdfReader(io.BytesIO(contents))
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
