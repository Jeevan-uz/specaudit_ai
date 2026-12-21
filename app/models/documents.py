import uuid

from typing import TYPE_CHECKING
from datetime import datetime
from sqlalchemy import (
    text,
    Uuid,
    Text,
    Integer,
    DateTime,
    BigInteger,
    func,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.document_pages import DocumentPage
    from app.models.chunks import Chunk
    from app.models.audit_runs import AuditRuns


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(Text)
    total_pages: Mapped[int] = mapped_column(Integer)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    file_size_bytes: Mapped[int] = mapped_column(BigInteger)
    sha256_hash: Mapped[str] = mapped_column(Text)
    pages: Mapped[list[DocumentPage]] = relationship(
        "DocumentPage", back_populates="document", cascade="all, delete-orphan"
    )
    chunks: Mapped[list[Chunk]] = relationship(
        "Chunk", back_populates="chunk", cascade="all, delete-orphan"
    )
    audits: Mapped[list[AuditRuns]] = relationship(
        "AuditRuns", back_populates="audit_run", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("id", "sha256_hash", name="uq_documents_hash"),
        CheckConstraint(
            "file_size_bytes > 0 AND file_size_bytes <= 15728640",
            name="chk_valid_file_size",
        ),
        CheckConstraint("total_pages > 0", name="chk_valid_pages"),
        CheckConstraint("sha256_hash ~ '^[0-9a-f]{64}$'", name="chk_valid_sha256_hash"),
    )
