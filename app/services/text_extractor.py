import PyPDF2
from PIL import Image
import pytesseract
from typing import Tuple

class TextExtractor:
    def extract_text(self, filepath: str, file_type: str) -> Tuple[bool, str]:
        try:
            if file_type == 'pdf':
                return self._extract_from_pdf(filepath)
            elif file_type == 'images':
                return self._extract_from_image(filepath)
            else:
                return False, f"Unsupported file type: {file_type}"
        except Exception as e:
            return False, f"Extraction error: {str(e)}"
    
    def _extract_from_pdf(self, filepath: str) -> Tuple[bool, str]:
        try:
            with open(filepath, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return True, text.strip()
        except Exception as e:
            return False, f"PDF extraction failed: {str(e)}"
    
    def _extract_from_image(self, filepath: str) -> Tuple[bool, str]:
        try:
            image = Image.open(filepath)
            text = pytesseract.image_to_string(image)
            return True, text.strip()
        except Exception as e:
            return False, f"OCR extraction failed: {str(e)}"