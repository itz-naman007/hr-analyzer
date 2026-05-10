import pdfplumber
import io

def extract_pdf_text(file_stream) -> str:
    """Extracts text from an uploaded PDF file stream."""
    text = ""
    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text
