import docx
import io

def extract_docx_text(file_stream) -> str:
    """Extracts text from an uploaded DOCX file stream."""
    doc = docx.Document(file_stream)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text
