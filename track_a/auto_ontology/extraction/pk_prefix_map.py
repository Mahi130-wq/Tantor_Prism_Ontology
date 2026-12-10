"""Map IRIS column prefixes (e.g. ARCIM from ARCIM_RowId) to table names."""

from track_a.auto_ontology.models import MetadataSnapshot


def build_pk_prefix_map(snapshot: MetadataSnapshot) -> dict[str, str]:
    """Return mapping of uppercase PK prefix -> IRIS table name."""
    prefix_map: dict[str, str] = {}
    for table_name, table_meta in snapshot.tables.items():
        for col in table_meta.columns:
            if col.name.endswith("_RowId"):
                prefix = col.name[: -len("_RowId")].upper()
                if prefix:
                    prefix_map[prefix] = table_name
    return prefix_map
