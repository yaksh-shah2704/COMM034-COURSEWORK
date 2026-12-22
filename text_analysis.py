
"""
Text analysis module for Quillnexa.

Contains functions for analysing text files
and extracting useful statistical information.
"""

from collections import Counter
from pathlib import Path

from stop_words import STOP_WORDS


def read_text_file(filename):
    """
    Read and return the contents of a text file.

    Parameters:
        filename (str): Path of the text file.

    Returns:
        str: Contents of the file.
    """
    file_path = Path(filename)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {filename}")

    if not file_path.is_file():
        raise ValueError(f"Not a valid file: {filename}")

    return file_path.read_text(encoding="utf-8")
