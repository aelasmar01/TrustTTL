from collections.abc import Iterator
from uuid import UUID

import pytest
from sqlalchemy import Engine, bindparam, text
from trustttl.infrastructure.db.database import create_engine_from_env, database_url_from_env


@pytest.fixture(scope="session")
def db_engine() -> Iterator[Engine]:
    try:
        database_url_from_env()
    except RuntimeError as error:
        pytest.skip(str(error))
    engine = create_engine_from_env()
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as error:  # noqa: BLE001
        pytest.skip(f"CockroachDB is not reachable: {type(error).__name__}")
    yield engine
    engine.dispose()


@pytest.fixture
def cleanup_records(db_engine: Engine) -> Iterator[list[UUID]]:
    ids: list[UUID] = []
    yield ids
    if not ids:
        return
    id_strings = [str(item) for item in ids]
    with db_engine.begin() as connection:
        connection.execute(
            text(
                """
                UPDATE alert_tunings
                SET current_justification_id = NULL
                WHERE id IN :ids
                """
            ).bindparams(
                bindparam("ids", expanding=True),
            ),
            {"ids": id_strings},
        )
        connection.execute(
            text(
                """
                DELETE FROM justification_evidence
                WHERE justification_id IN :ids OR evidence_document_id IN :ids
                """
            ).bindparams(bindparam("ids", expanding=True)),
            {"ids": id_strings},
        )
        for table in (
            "notifications",
            "audit_events",
            "renewal_reviews",
            "justifications",
            "alert_tunings",
            "evidence_documents",
        ):
            connection.execute(
                text(f"DELETE FROM {table} WHERE id IN :ids").bindparams(
                    bindparam("ids", expanding=True)
                ),
                {"ids": id_strings},
            )
