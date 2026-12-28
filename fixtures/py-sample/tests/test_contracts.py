"""Starter suite for py_sample.contracts (kept deliberately passing)."""

from py_sample import slugify, word_count


def test_slugify_basic():
    assert slugify("Hello World") == "hello-world"


def test_slugify_strips_punctuation():
    assert slugify("  R&D: done!  ") == "rd-done"


def test_slugify_collapses_whitespace():
    assert slugify("a   b\tc\nd") == "a-b-c-d"


def test_word_count_two_words():
    assert word_count("hello world") == 2


def test_word_count_single():
    assert word_count("solo") == 1
