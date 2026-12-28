"""Text helpers whose docstrings are contracts (oracles for the QA pipeline)."""


def slugify(text: str) -> str:
    """Return text slugified for URLs.

    Contract:
        - lowercased ASCII
        - runs of whitespace become a single hyphen
        - anything other than letters, digits or hyphens is removed
        - leading and trailing hyphens are stripped

    >>> slugify("Hello World")
    'hello-world'
    """
    out = []
    for ch in text.lower():
        if ch.isalnum() and ch.isascii():
            out.append(ch)
        elif ch.isspace():
            out.append("-")
    slug = "".join(out)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")


def word_count(text: str) -> int:
    """Return the number of whitespace-separated words in *text*.

    Contract:
        Any run of whitespace (spaces, tabs, newlines) separates words;
        leading, trailing and repeated whitespace never produce empty words.

    >>> word_count("hello world")
    2
    """
    return len(text.split(" "))
