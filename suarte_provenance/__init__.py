"""Local-first evidence review for historical works of art."""
__version__ = "0.1.0"
from .engine import compare, review, validate_document
__all__ = ["compare", "review", "validate_document"]
