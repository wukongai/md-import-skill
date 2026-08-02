"""Public core for the md-import-skill development candidate."""

__version__ = "0.1.0rc5"

from .config import configure_default_output, resolve_output_directory
from .conversion import ConversionResult, convert_document
from .routing import Engine, ImportFailure, SourceKind

__all__ = [
    "ConversionResult",
    "Engine",
    "ImportFailure",
    "SourceKind",
    "configure_default_output",
    "convert_document",
    "resolve_output_directory",
]
