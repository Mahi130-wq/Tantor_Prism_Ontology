"""Primary key, foreign key (_DR), and parent reference (ParRef) detector."""

from dataclasses import dataclass, field

from track_a.auto_ontology.models import ColumnMeta, TableMeta


@dataclass
class TableKeys:
    table_name: str
    pk_columns: list[str] = field(default_factory=list)
    dr_columns: list[ColumnMeta] = field(default_factory=list)
    parref_columns: list[ColumnMeta] = field(default_factory=list)


def detect_table_keys(table: TableMeta) -> TableKeys:
    """Identify PK, _DR, and ParRef columns for a single table."""
    keys = TableKeys(table_name=table.table_name)
    for col in table.columns:
        if col.is_pk or col.name.endswith("_RowId"):
            keys.pk_columns.append(col.name)
        if col.name.endswith("_DR"):
            keys.dr_columns.append(col)
        if col.name.endswith("ParRef"):
            keys.parref_columns.append(col)
    return keys
