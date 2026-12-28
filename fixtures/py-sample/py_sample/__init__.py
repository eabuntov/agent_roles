"""py_sample: a tiny fixture package for smoke-testing the QA roles.

Docstrings below are contracts: they state the expected behaviour, and the
QA pipeline treats them as oracles.
"""

from .bounded import clamp, is_adult
from .contracts import slugify, word_count

__all__ = ["clamp", "is_adult", "slugify", "word_count"]
