from enum import StrEnum
from datetime import datetime
from sqlalchemy import (
    String,
    Integer,
    DateTime,
    func,
    Boolean,
    ForeignKey)
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base

class Role(StrEnum):
    STUDENT = "student"
    LECTURER = "lecturer"


class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    university_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[Role] = mapped_column(String, nullable=False, index=True)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    
    major: Mapped[str | None] = mapped_column(String, default=None) # student only
    department: Mapped[str | None] = mapped_column(String, default=None) # lecturer only
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

# Courses the lecturer have, they can create more and add students to via link/qr
class Course(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lecturer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

# The quizzes that happens tied to the courses table with questions, answers, etc
class Quiz(Base):
    pass

# The answers per student on quizzes per quizzes in courses
class QuizEntry(Base):
    pass