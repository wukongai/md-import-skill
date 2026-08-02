"""Public core for the md-import-skill development candidate."""

__version__ = "0.1.0rc4"

from .conversion import ConversionResult, convert_document
from .routing import ImportFailure, SourceKind

__all__ = [
    "ConversionResult",
    "ImportFailure",
    "SourceKind",
    "convert_document",
]
