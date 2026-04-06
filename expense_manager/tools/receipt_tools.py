"""
Receipt processing utilities for the Smart Expense Auditor.
"""

import base64
import os


def encode_image_to_base64(image_path: str) -> str:
    """
    Reads an image file from disk and returns a base64-encoded string.

    Args:
        image_path: Absolute or relative path to the image file.

    Returns:
        Base64-encoded string of the image data.
    """
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_image_mime_type(image_path: str) -> str:
    """
    Returns the MIME type based on the image file extension.

    Args:
        image_path: Path to the image file.

    Returns:
        MIME type string (e.g. 'image/png', 'image/jpeg').
    """
    ext = os.path.splitext(image_path)[1].lower()
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".gif": "image/gif",
        ".bmp": "image/bmp",
    }
    return mime_map.get(ext, "image/jpeg")


def encode_image_bytes_to_base64(image_bytes: bytes) -> str:
    """
    Encodes raw image bytes to a base64 string.

    Args:
        image_bytes: Raw bytes of the image.

    Returns:
        Base64-encoded string.
    """
    return base64.b64encode(image_bytes).decode("utf-8")
