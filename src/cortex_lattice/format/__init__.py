""" .lattice bundle format: header, sections, validate, reader, writer, legacy. """

from cortex_lattice.format.header import (
    FORMAT_VERSION_MAJOR,
    FORMAT_VERSION_MINOR,
    MAGIC,
    Header,
)
from cortex_lattice.format.reader import LatticeReader
from cortex_lattice.format.sections import SectionEntry, known_section_names
from cortex_lattice.format.validate import ValidationError, validate_bundle
from cortex_lattice.format.writer import LatticeWriter

__all__ = [
    "MAGIC",
    "FORMAT_VERSION_MAJOR",
    "FORMAT_VERSION_MINOR",
    "Header",
    "SectionEntry",
    "known_section_names",
    "ValidationError",
    "validate_bundle",
    "LatticeReader",
    "LatticeWriter",
]
