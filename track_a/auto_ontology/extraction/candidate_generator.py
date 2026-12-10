"""Generate relationship candidates from metadata and known mappings."""

import re

from track_a.auto_ontology.extraction.key_detector import detect_table_keys
from track_a.auto_ontology.extraction.pk_prefix_map import build_pk_prefix_map
from track_a.auto_ontology.models import MetadataSnapshot, RelationshipCandidate

_DES_REF_RE = re.compile(r"Des\s+Ref\s+to\s+([A-Za-z0-9_]+)", re.IGNORECASE)


def generate_candidates(snapshot: MetadataSnapshot) -> list[RelationshipCandidate]:
    """Extract relationship candidates from _DR and ParRef columns."""
    prefix_map = build_pk_prefix_map(snapshot)
    candidates: list[RelationshipCandidate] = []
    seen: set[str] = set()

    for table_name, table_meta in snapshot.tables.items():
        keys = detect_table_keys(table_meta)

        for col in keys.dr_columns:
            target_table = None
            match = _DES_REF_RE.search(col.description)
            if match:
                ref_name = match.group(1)
                if ref_name in snapshot.tables:
                    target_table = ref_name
                elif ref_name.upper() in prefix_map:
                    target_table = prefix_map[ref_name.upper()]

            if target_table and target_table in snapshot.tables:
                target_pk = snapshot.tables[target_table].pk_column or "RowId"
                cid = f"{table_name}.{col.name}->{target_table}.{target_pk}"
                if cid not in seen:
                    seen.add(cid)
                    candidates.append(
                        RelationshipCandidate(
                            candidate_id=cid,
                            from_table=table_name,
                            from_column=col.name,
                            to_table=target_table,
                            to_column=target_pk,
                            rel_type="REFERENCES",
                            confidence=0.90,
                            method="dr_rule",
                            evidence={"description": col.description},
                        )
                    )

        for col in keys.parref_columns:
            parent_table = col.description.split()[0] if col.description else ""
            if parent_table in snapshot.tables:
                target_pk = snapshot.tables[parent_table].pk_column or "RowId"
                cid = f"{table_name}.{col.name}->{parent_table}.{target_pk}"
                if cid not in seen:
                    seen.add(cid)
                    candidates.append(
                        RelationshipCandidate(
                            candidate_id=cid,
                            from_table=table_name,
                            from_column=col.name,
                            to_table=parent_table,
                            to_column=target_pk,
                            rel_type="CHILD_OF",
                            confidence=0.95,
                            method="parref_rule",
                            evidence={"description": col.description},
                        )
                    )

    return candidates
