import os
import sys
import logging

# Ensure we can import from the project root
sys.path.append(os.getcwd())

from expense_manager.tools.ocr_tools import extract_text_from_image

# Setup basic logging
logging.basicConfig(level=logging.INFO)

def test_ocr():
    # Use the sample receipt I generated earlier
    sample_path = os.path.join("sample_receipts", "starbucks_receipt.png")
    
    if not os.path.exists(sample_path):
        print(f"❌ Error: Sample receipt not found at {sample_path}")
        return

    print(f"[TEST] Testing OCR extraction on: {sample_path}")
    print("[INFO] Please wait, initializing EasyOCR and extracting text...")
    
    try:
        text = extract_text_from_image(sample_path)
        print("\n--- OCR RESULTS ---")
        if text and not text.startswith("Error"):
            print(f"[SUCCESS] Text Detected:\n\n{text}")
            print("\n-------------------")
            print("OCR is WORKING correctly!")
        else:
            print(f"[FAILED] Extraction Failed: {text}")
    except Exception as e:
        print(f"[ERROR] Unexpected error during test: {e}")

if __name__ == "__main__":
    test_ocr()
