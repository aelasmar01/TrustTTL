from __future__ import annotations

from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

from sqlalchemy import Engine, text
from trustttl.infrastructure.db.vector import deterministic_vector, vector_literal


def test_schema_contains_required_tables(db_engine: Engine) -> None:
    with db_engine.connect() as connection:
        table_names = set(
            connection.execute(
                text(
                    """
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = current_schema()
                    """
                )
            ).scalars()
        )

    assert {
        "alert_tunings",
        "justifications",
        "evidence_documents",
        "justification_evidence",
        "renewal_reviews",
        "audit_events",
        "notifications",
    } <= table_names


def test_vector_column_accepts_1024_dimensions_and_can_be_queried(
    db_engine: Engine,
    cleanup_records: list[object],
) -> None:
    evidence_id = uuid4()
    cleanup_records.append(evidence_id)
    now = datetime.now(tz=UTC)
    vector = deterministic_vector(str(evidence_id))
    vector_text = vector_literal(vector)
    content = f"Synthetic integration evidence {evidence_id}"

    with db_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO evidence_documents (
                    id,
                    title,
                    document_type,
                    content_text,
                    content_hash,
                    source_uri,
                    source_authority,
                    collected_at,
                    fresh_until,
                    embedding,
                    metadata,
                    created_at
                )
                VALUES (
                    :id,
                    :title,
                    :document_type,
                    :content_text,
                    :content_hash,
                    :source_uri,
                    :source_authority,
                    :collected_at,
                    :fresh_until,
                    CAST(:embedding AS VECTOR(1024)),
                    CAST(:metadata AS JSONB),
                    :created_at
                )
                """
            ),
            {
                "id": str(evidence_id),
                "title": "Synthetic integration evidence",
                "document_type": "INTEGRATION_TEST",
                "content_text": content,
                "content_hash": sha256(content.encode()).hexdigest(),
                "source_uri": "synthetic://integration",
                "source_authority": "SYNTHETIC",
                "collected_at": now,
                "fresh_until": now + timedelta(days=30),
                "embedding": vector_text,
                "metadata": '{"synthetic":true}',
                "created_at": now,
            },
        )
        row = connection.execute(
            text(
                """
                SELECT vector_dims(embedding) AS dimensions,
                       embedding <-> CAST(:embedding AS VECTOR(1024)) AS l2_distance
                FROM evidence_documents
                WHERE id = :id
                """
            ),
            {"id": str(evidence_id), "embedding": vector_text},
        ).one()

    assert row.dimensions == 1024
    assert float(row.l2_distance) == 0.0


def test_vector_index_exists(db_engine: Engine) -> None:
    with db_engine.connect() as connection:
        rows = connection.execute(
            text(
                """
                SELECT index_name
                FROM [SHOW INDEXES FROM evidence_documents]
                WHERE index_name = 'idx_evidence_documents_embedding'
                """
            )
        ).all()

    assert rows
