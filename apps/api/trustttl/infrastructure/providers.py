from collections.abc import Sequence
from dataclasses import dataclass
from hashlib import sha256
from typing import Protocol


@dataclass(frozen=True)
class StoredEvidence:
    evidence_id: str
    uri: str
    content_hash: str


@dataclass(frozen=True)
class NotificationReceipt:
    notification_id: str
    recipient: str


class DatabaseProvider(Protocol):
    def healthcheck(self) -> bool:
        """Return whether the configured data store is reachable."""


class EmbeddingProvider(Protocol):
    def embed_text(self, text: str) -> Sequence[float]:
        """Return an embedding vector for the given text."""


class EvidenceStorageProvider(Protocol):
    def store_text(self, evidence_id: str, content: str) -> StoredEvidence:
        """Store evidence content and return metadata."""


class NotificationProvider(Protocol):
    def send(self, recipient: str, subject: str, body: str) -> NotificationReceipt:
        """Send a notification and return a receipt."""


class FakeDatabaseProvider:
    def healthcheck(self) -> bool:
        return True


class FakeEmbeddingProvider:
    dimensions = 8

    def embed_text(self, text: str) -> list[float]:
        seed = sum(ord(character) for character in text)
        return [float((seed + index) % 17) / 17.0 for index in range(self.dimensions)]


class FakeEvidenceStorageProvider:
    def store_text(self, evidence_id: str, content: str) -> StoredEvidence:
        content_hash = sha256(f"{evidence_id}:{content}".encode()).hexdigest()
        return StoredEvidence(
            evidence_id=evidence_id,
            uri=f"fake://evidence/{evidence_id}",
            content_hash=content_hash,
        )


class FakeNotificationProvider:
    def send(self, recipient: str, subject: str, body: str) -> NotificationReceipt:
        fingerprint = sha256(f"{recipient}:{subject}:{body}".encode()).hexdigest()[:16]
        return NotificationReceipt(
            notification_id=f"fake-notification-{fingerprint}",
            recipient=recipient,
        )
