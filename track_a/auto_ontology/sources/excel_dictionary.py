"""Excel dictionary source adapter for Track A metadata."""

from pathlib import Path
from typing import Any

import openpyxl

from track_a.auto_ontology.models import ColumnMeta, MetadataSnapshot, TableMeta
from track_a.auto_ontology.settings import ROOT_DIR, load_yaml_config


def _to_bool(val: Any, default: bool = False) -> bool:
    if val is None:
        return default
    return str(val).strip().upper() in {"YES", "TRUE", "1", "Y"}


def load_excel_metadata(excel_path: Path | None = None) -> MetadataSnapshot:
    """Load Track A table and column metadata from the Excel dictionary."""
    if excel_path is None:
        cfg = load_yaml_config("prism.yaml")
        rel_path = cfg.get("source", {}).get(
            "excel_path", "data/metadata/workbook/iris_dictionary.xlsx"
        )
        excel_path = ROOT_DIR / rel_path

    wb = openpyxl.load_workbook(excel_path, read_only=True, data_only=True)
    ws = wb["Track A – Dictionary"]

    rows = ws.iter_rows(values_only=True)
    header: list[str] = []
    for idx, row in enumerate(rows, start=1):
        if idx == 4:
            header = [str(c).strip() if c is not None else "" for c in row]
            break

    col_idx = {name: i for i, name in enumerate(header)}
    tables: dict[str, TableMeta] = {}

    for row in rows:
        table_name = row[col_idx["IRIS table"]]
        col_name = row[col_idx["Column name"]]
        if not table_name or not col_name:
            continue

        table_name = str(table_name).strip()
        col_name = str(col_name).strip()
        dtype = str(row[col_idx["Data type"]] or "string").strip()
        desc_iris = str(row[col_idx["Description (IRIS)"]] or "").strip()
        meaning = str(row[col_idx["Meaning in plain words"]] or "").strip()
        description = desc_iris or meaning

        is_pk = _to_bool(row[col_idx["Primary key"]]) or _to_bool(row[col_idx["Identity"]])
        is_unique = _to_bool(row[col_idx["Unique"]])
        nullable = _to_bool(row[col_idx["Nullable"]], default=True)

        col_meta = ColumnMeta(
            name=col_name,
            dtype=dtype,
            is_pk=is_pk,
            is_unique=is_unique,
            nullable=nullable,
            description=description,
        )

        if table_name not in tables:
            tables[table_name] = TableMeta(table_name=table_name)
        tables[table_name].columns.append(col_meta)

        if (is_pk or col_name.endswith("_RowId")) and tables[table_name].pk_column is None:
            tables[table_name].pk_column = col_name

    wb.close()
    return MetadataSnapshot(source_mode="excel", tables=tables)
