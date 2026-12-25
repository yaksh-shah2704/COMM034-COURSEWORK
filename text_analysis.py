"""
Text analysis module for Quillnexa.

Contains functions for analysing text files
and extracting useful statistical information.
"""

import re
import statistics
import json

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

def extract_words(text):
    """
    Extract words from text and normalise them to lowercase.

    Handles punctuation and preserves words containing apostrophes.
    """

    pattern = r"\b[^\W\d_]+(?:['’][^\W\d_]+)*\b"

    return re.findall(pattern, text.lower())

def split_sentences(text):
    """
    Split text into sentences using . ! and ? as boundaries.

    Closing quotation marks and brackets are handled.
    """

    if not text or not text.strip():
        return []

    sentences = re.split(
        r'(?<=[.!?])["\'”’)\]]*\s+',
        text.strip()
    )

    return [sentence.strip() for sentence in sentences if sentence.strip()]

def get_top_words(filename):
    """
    Calculate the 50 most frequent words in a text file,
    excluding the specified stop words.
    """

    text = read_text_file(filename)

    words = extract_words(text)

    total_words = len(words)

    filtered_words = [
        word for word in words
        if word not in STOP_WORDS
    ]

    word_counts = Counter(filtered_words)

    top_words = sorted(
        word_counts.items(),
        key=lambda item: (-item[1], item[0])
    )[:50]

    return {
        "total_words": total_words,
        "filtered_words": len(filtered_words),
        "unique_words": len(word_counts),
        "top_words": top_words
    }
    
def get_sentence_starts(filename):
    """
    Find the 30 most frequently used words
    at the beginning of sentences.
    """

    text = read_text_file(filename)

    sentences = split_sentences(text)

    sentence_starts = []

    for sentence in sentences:
        words = extract_words(sentence)

        if words:
            sentence_starts.append(words[0])

    word_counts = Counter(sentence_starts)

    top_starts = sorted(
        word_counts.items(),
        key=lambda item: (-item[1], item[0])
    )[:30]

    total_sentences = len(sentence_starts)

    results = []

    for word, count in top_starts:
        percentage = (count / total_sentences) * 100

        results.append({
            "word": word,
            "count": count,
            "percentage": round(percentage, 2)
        })

    return {
        "total_sentences": total_sentences,
        "top_starts": results
    }
    
def get_sentence_starts(filename):
    """
    Find the 30 most frequently used words
    at the beginning of sentences.
    """

    text = read_text_file(filename)

    sentences = split_sentences(text)

    sentence_starts = []

    for sentence in sentences:
        words = extract_words(sentence)

        if words:
            sentence_starts.append(words[0])

    word_counts = Counter(sentence_starts)

    top_starts = sorted(
        word_counts.items(),
        key=lambda item: (-item[1], item[0])
    )[:30]

    total_sentences = len(sentence_starts)

    results = []

    for word, count in top_starts:
        percentage = (count / total_sentences) * 100

        results.append({
            "word": word,
            "count": count,
            "percentage": round(percentage, 2)
        })

    return {
        "total_sentences": total_sentences,
        "top_starts": results
    }
    
def get_sentence_statistics(filename):
    """
    Calculate statistical measures of sentence lengths.
    Sentence length is measured in number of words.
    """

    text = read_text_file(filename)

    sentences = split_sentences(text)

    sentence_lengths = []

    for sentence in sentences:
        words = extract_words(sentence)

        if words:
            sentence_lengths.append(len(words))

    if not sentence_lengths:
        return {
            "total_sentences": 0,
            "mean": 0,
            "median": 0,
            "standard_deviation": 0,
            "minimum": 0,
            "maximum": 0
        }

    return {
        "total_sentences": len(sentence_lengths),
        "mean": round(statistics.mean(sentence_lengths), 2),
        "median": statistics.median(sentence_lengths),
        "standard_deviation": round(
            statistics.pstdev(sentence_lengths), 2
        ),
        "minimum": min(sentence_lengths),
        "maximum": max(sentence_lengths)
    }
    
def analyze_file(filename):
    """
    Run all three text analyses on a single file.

    Returns a combined dictionary containing all results.
    """

    return {
        "filename": str(filename),
        "word_frequency": get_top_words(filename),
        "sentence_starts": get_sentence_starts(filename),
        "sentence_statistics": get_sentence_statistics(filename)
    }
    
def export_results_to_json(results, output_path):
    """
    Export analysis results into a formatted JSON file.
    """

    output_file = Path(output_path)

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    return output_file