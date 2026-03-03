from fastapi import UploadFile
from typing import Tuple

ALLOWED_EXTENSION = ".pdf"
ALLOWED_CONTENT_TYPE = "application/pdf"


def validate_file_extension(file: UploadFile) -> Tuple[bool, str]:
    """Validate file extension"""
    if not file.filename.lower().endswith(ALLOWED_EXTENSION):
        return False, "Only PDF files are allowed"

    if file.content_type != ALLOWED_CONTENT_TYPE:
        return False, "File must be a valid PDF (application/pdf)"

    return True, "File is valid"
