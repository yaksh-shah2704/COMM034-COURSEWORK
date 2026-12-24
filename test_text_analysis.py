import pytest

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