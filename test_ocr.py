import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from expense_manager.tools.ocr_tools import extract_text_from_image

def test_ocr_tool():
    print("Testing OCR Tool...")
    # Test with non-existent file
    res = extract_text_from_image("non_existent.jpg")
    print(f"Non-existent file test: {res}")
    
    # Test with empty path
    res = extract_text_from_image("")
    print(f"Empty path test: {res}")

if __name__ == "__main__":
    test_ocr_tool()
