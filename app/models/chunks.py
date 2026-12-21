import uuid

from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy import (
    BigInteger,
    Integer,
    Uuid,
    Text,
    Identity,
    CheckConstraint,
    UniqueConstraint,
    ForeignKey,
    Computed,
    Index,
)
from app.database import Base

if TYPE_CHECKING:
    from app.models.documents import Document


class Chunk(Base):
    __tablename__ = "chunks"
    document_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("documents.id", ondelete="CASCADE"),
    )
    chunk_id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    chunk_index: Mapped[int] = mapped_column(Integer)
    page_start: Mapped[int] = mapped_column(Integer)
    page_end: Mapped[int] = mapped_column(Integer)
    chunk_start: Mapped[int] = mapped_column(Integer)
    chunk_end: Mapped[int] = mapped_column(Integer)
    chunk_text: Mapped[str] = mapped_column(Text)
    search_vector: Mapped[str] = mapped_column(
        TSVECTOR,
        Computed("to_tsvector('english', coalesce(chunk_text, ' '))", persisted=True),
    )

    chunk: Mapped["Document"] = relationship("Document", back_populates="chunks")

    __table_args__ = (
        UniqueConstraint(document_id, chunk_index, name="unq_document_chunk_index"),
        CheckConstraint("page_start > 0", name="chk_valid_page_start"),
        CheckConstraint("page_end >= page_start", name="chk_valid_page_end"),
        CheckConstraint("chunk_start >= 0", name="chk_valid_chunk_start"),
        CheckConstraint("chunk_end > chunk_start", name="chk_valid_chunk_end"),
        Index("idx_chunk_search", "search_vector", postgresql_using="gin"),
    )
