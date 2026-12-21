import uuid

from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, Text, CheckConstraint, ForeignKey, Uuid

from app.database import Base

if TYPE_CHECKING:
    from app.models.documents import Document


class DocumentPage(Base):
    __tablename__ = "document_pages"

    document_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True
    )
    page_num: Mapped[int] = mapped_column(Integer, primary_key=True)
    text: Mapped[str] = mapped_column(Text)

    document: Mapped["Document"] = relationship("Document", back_populates="pages")

    __table_args__ = (CheckConstraint("page_num > 0", name="chk_valid_page_num"),)
