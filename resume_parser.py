import io
import pdfplumber
from fastapi import UploadFile

async def extract_skills_from_pdf(resume: UploadFile) -> str:
    contents = await resume.read()
    text = ""
    with pdfplumber.open(io.BytesIO(contents)) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text
