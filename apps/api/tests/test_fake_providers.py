from trustttl.infrastructure.providers import (
    FakeEmbeddingProvider,
    FakeEvidenceStorageProvider,
    FakeNotificationProvider,
)


def test_fake_embeddings_are_deterministic() -> None:
    provider = FakeEmbeddingProvider()

    first = provider.embed_text("authorized phishing simulation")
    second = provider.embed_text("authorized phishing simulation")

    assert first == second
    assert len(first) == provider.dimensions


def test_fake_evidence_storage_returns_metadata() -> None:
    provider = FakeEvidenceStorageProvider()

    stored = provider.store_text("ev-1", "synthetic evidence")

    assert stored.evidence_id == "ev-1"
    assert stored.uri == "fake://evidence/ev-1"
    assert stored.content_hash


def test_fake_notifications_return_receipt() -> None:
    provider = FakeNotificationProvider()

    receipt = provider.send("demo-analyst", "Review requested", "Synthetic message")

    assert receipt.notification_id.startswith("fake-notification-")
    assert receipt.recipient == "demo-analyst"

