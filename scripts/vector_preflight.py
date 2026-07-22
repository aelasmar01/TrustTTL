from __future__ import annotations

from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

from sqlalchemy import text

from trustttl.infrastructure.db.database import create_engine_from_env
from trustttl.infrastructure.db.vector import deterministic_vector, vector_literal


def main() -> None:
    engine = create_engine_from_env()
    evidence_id = uuid4()
    now = datetime.now(tz=UTC)
    vector = deterministic_vector(str(evidence_id))
    vector_text = vector_literal(vector)
    content = f"Synthetic vector preflight evidence {evidence_id}"
    content_hash = sha256(content.encode()).hexdigest()

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                UPSERT INTO evidence_documents (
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
                "title": "Synthetic vector preflight evidence",
                "document_type": "PREFLIGHT",
                "content_text": content,
                "content_hash": content_hash,
                "source_uri": "synthetic://preflight",
                "source_authority": "SYNTHETIC",
                "collected_at": now,
                "fresh_until": now + timedelta(days=30),
                "embedding": vector_text,
                "metadata": '{"scenario":"vector_preflight","synthetic":true}',
                "created_at": now,
            },
        )
        row = connection.execute(
            text(
                """
                SELECT
                    id,
                    title,
                    vector_dims(embedding) AS dimensions,
                    embedding <-> CAST(:embedding AS VECTOR(1024)) AS l2_distance
                FROM evidence_documents
                WHERE id = :id
                ORDER BY embedding <-> CAST(:embedding AS VECTOR(1024))
                LIMIT 1
                """
            ),
            {"id": str(evidence_id), "embedding": vector_text},
        ).one()

    print(
        {
            "vector_preflight": "ok",
            "evidence_id": str(row.id),
            "title": row.title,
            "dimensions": row.dimensions,
            "l2_distance": float(row.l2_distance),
            "password_logged": False,
        }
    )


if __name__ == "__main__":
    main()
