"""Unified schema reader dispatching to the configured source adapter."""

from track_a.auto_ontology.models import MetadataSnapshot
from track_a.auto_ontology.settings import get_settings
from track_a.auto_ontology.sources.excel_dictionary import load_excel_metadata


def read_schema(source_mode: str | None = None) -> MetadataSnapshot:
    """Load MetadataSnapshot from excel, local_pg, or iris."""
    mode = (source_mode or get_settings().source_mode).lower()
    if mode == "excel":
        return load_excel_metadata()
    raise NotImplementedError(f"Source mode '{mode}' adapter not implemented yet.")
