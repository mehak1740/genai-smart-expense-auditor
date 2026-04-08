"""
OCR tools for extracting text from receipt images using EasyOCR.
This is a robust, pure-Python fallback that doesn't require Tesseract binaries.
"""

import easyocr
import os
import logging
from PIL import Image

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the EasyOCR reader (this will download models on first run)
# We support English by default for receipts
try:
    reader = easyocr.Reader(['en'], gpu=False) # Use CPU for maximum compatibility
    logger.info("EasyOCR initialized successfully (CPU mode).")
except Exception as e:
    logger.error(f"Failed to initialize EasyOCR: {e}")
    reader = None

def extract_text_from_image(image_path: str) -> str:
    """
    Extracts raw text from an image file using EasyOCR.
    
    Args:
        image_path: Absolute path to the image file.
        
    Returns:
        The extracted text as a string.
    """
    if not os.path.exists(image_path):
        return f"Error: Image file not found at {image_path}"

    if reader is None:
        return "Error: EasyOCR reader could not be initialized. Check console logs for details."

    try:
        # EasyOCR can take a file path directly
        results = reader.readtext(image_path)
        
        # results is a list of tuples: (bbox, text, confidence)
        extracted_text = " ".join([res[1] for res in results])
        
        if not extracted_text.strip():
            return "OCR completed but no text was detected in the image."
            
        return extracted_text.strip()
    except Exception as e:
        logger.error(f"EasyOCR failed: {e}")
        return f"Error during OCR extraction: {str(e)}"
