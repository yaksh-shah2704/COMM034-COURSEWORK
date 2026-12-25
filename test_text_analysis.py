import pytest
import json
import subprocess
import sys
from pathlib import Path

from text_analysis import export_results_to_json

from text_analysis import (
    extract_words,
    split_sentences,
    get_top_words,
    get_sentence_starts,
    get_sentence_statistics
)


def test_extract_words():
    text = "Python is GREAT! Python's useful."

    assert extract_words(text) == [
        "python", "is", "great", "python's", "useful"
    ]


def test_split_sentences():
    text = "Python works. Cloud scales! Is it useful?"

    assert len(split_sentences(text)) == 3


def test_top_words(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text(
        "Python Python Python cloud cloud the and",
        encoding="utf-8"
    )

    result = get_top_words(file)

    assert result["total_words"] == 7
    assert result["filtered_words"] == 5
    assert result["unique_words"] == 2
    assert result["top_words"] == [
        ("python", 3),
        ("cloud", 2)
    ]


def test_sentence_starts(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text(
        "Python works. Python scales! Cloud works.",
        encoding="utf-8"
    )

    result = get_sentence_starts(file)

    assert result["total_sentences"] == 3
    assert result["top_starts"][0]["word"] == "python"
    assert result["top_starts"][0]["count"] == 2


def test_sentence_statistics(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text(
        "Python works. Cloud computing is useful!",
        encoding="utf-8"
    )

    result = get_sentence_statistics(file)

    assert result["total_sentences"] == 2
    assert result["mean"] == 3
    assert result["median"] == 3
    assert result["minimum"] == 2
    assert result["maximum"] == 4


def test_empty_file(tmp_path):
    file = tmp_path / "empty.txt"
    file.write_text("", encoding="utf-8")

    assert get_top_words(file)["top_words"] == []
    assert get_sentence_starts(file)["total_sentences"] == 0
    assert get_sentence_statistics(file)["total_sentences"] == 0


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        get_top_words("does_not_exist.txt")
        
def test_word_frequency_is_case_insensitive(tmp_path):
    file = tmp_path / "case.txt"
    file.write_text(
        "Python python PYTHON Cloud",
        encoding="utf-8"
    )

    result = get_top_words(file)

    assert result["top_words"][0] == ("python", 3)


def test_word_frequency_ties_are_alphabetical(tmp_path):
    file = tmp_path / "ties.txt"
    file.write_text(
        "banana apple cherry",
        encoding="utf-8"
    )

    result = get_top_words(file)

    assert result["top_words"] == [
        ("apple", 1),
        ("banana", 1),
        ("cherry", 1)
    ]


def test_sentence_statistics_with_one_sentence(tmp_path):
    file = tmp_path / "single.txt"
    file.write_text("Python is useful.", encoding="utf-8")

    result = get_sentence_statistics(file)

    assert result["total_sentences"] == 1
    assert result["mean"] == 3
    assert result["median"] == 3
    assert result["standard_deviation"] == 0


def test_punctuation_only_file(tmp_path):
    file = tmp_path / "punctuation.txt"
    file.write_text("!!! ... ???", encoding="utf-8")

    assert get_top_words(file)["top_words"] == []
    assert get_sentence_starts(file)["total_sentences"] == 0
    assert get_sentence_statistics(file)["total_sentences"] == 0
    
def test_json_export(tmp_path):
    results = {
        "filename": "sample.txt",
        "total_words": 10,
        "top_words": [["python", 5]]
    }

    output_file = tmp_path / "results" / "report.json"

    export_results_to_json(results, output_file)

    assert output_file.exists()

    with output_file.open(encoding="utf-8") as file:
        exported_data = json.load(file)

    assert exported_data == results


def test_cli_success(tmp_path):
    input_file = tmp_path / "sample.txt"
    output_file = tmp_path / "report.json"

    input_file.write_text(
        "Python is useful. Python is powerful!",
        encoding="utf-8"
    )

    cli_file = Path(__file__).with_name("cli.py")

    result = subprocess.run(
        [
            sys.executable,
            str(cli_file),
            str(input_file),
            "--output",
            str(output_file)
        ],
        capture_output=True,
        text=True
    )

    assert result.returncode == 0
    assert "Analysis completed successfully!" in result.stdout
    assert output_file.exists()


def test_cli_missing_file():
    cli_file = Path(__file__).with_name("cli.py")

    result = subprocess.run(
        [
            sys.executable,
            str(cli_file),
            "missing_file.txt"
        ],
        capture_output=True,
        text=True
    )

    assert result.returncode != 0
    assert "Error:" in result.stderr
    
def test_extract_words_with_hyphens_and_apostrophes():
    text = "Python's cloud-based tools are user-friendly."
    assert extract_words(text) == [
        "python's",
        "cloud",
        "based",
        "tools",
        "are",
        "user",
        "friendly"
    ]


def test_split_sentences_with_quotes_and_brackets():
    text = '"Python works!" \'Cloud scales.\' (Data matters?)'
    sentences = split_sentences(text)

    assert len(sentences) == 3


def test_extract_words_with_unicode():
    text = "Café Python naïve"
    assert extract_words(text) == [
        "café",
        "python",
        "naïve"
    ]


def test_whitespace_only_file(tmp_path):
    file = tmp_path / "whitespace.txt"
    file.write_text("   \n  \t  ", encoding="utf-8")

    assert get_top_words(file)["total_words"] == 0
    assert get_sentence_starts(file)["total_sentences"] == 0
    assert get_sentence_statistics(file)["total_sentences"] == 0