from enum import StrEnum
from datetime import datetime
from sqlalchemy import (
    String,
    Integer,
    DateTime,
    func,
    Boolean,
    ForeignKey,
    Table,
    Column)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database import Base

class Role(StrEnum):
    STUDENT = "student"
    LECTURER = "lecturer"

# course_enrollments is an association table that ensures a many to many relationship 
# between the users and courses tables. 
course_enrollments = Table(
    "course_enrollments",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("course_id", Integer, ForeignKey("courses.id", ondelete="CASCADE"), primary_key=True)
)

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
    
    # This will fetch a many to one to the lecturer obeject in Course model but not create a column
    #it will lazy-load and only returns the lecturer courses only when accessed automatically
    # lecturer only
    courses: Mapped[list["Course"]] = relationship(
        back_populates="lecturer",
        foreign_keys="[Course.lecturer_id]"
    )
    
    # A many to many relation
    # student only
    enrolled_courses: Mapped[list["Course"]] = relationship(
        secondary=course_enrollments,
        back_populates="students"
    )
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

# Courses the lecturer have, they can create more and add students to via link/qr
class Course(Base):
    __tablename__ = "courses"
        
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_name: Mapped[str] = mapped_column(String, nullable=False)
    course_id: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True) # Randomly generated id to create a link for students to join
    lecturer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # A one to many relationship to the users table that returns the lecturer of this course
    lecturer: Mapped["User"] = relationship(
        back_populates="courses",
        foreign_keys=[lecturer_id] # This is not normally needed, but here SQLAlchemy won't know which foregin key to use because we have two relations
    )
    
    students: Mapped[list["User"]] = relationship(
        secondary=course_enrollments, # This tells SQLAlchemy to use the association table for ensuring many to many relation
        back_populates="enrolled_courses"
    )
    
    quizzes: Mapped[list["Quiz"]] = relationship(
        back_populates="course",
        foreign_keys="[Quiz.course_id]"
    )
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

# The quizzes that happens tied to the courses table with questions, answers, etc
class Quiz(Base):
    __tablename__ = "quizzes"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    quiz_id: Mapped[str | None] = mapped_column(String, index=True, default=None) # This is the quiz id used to join, it is nullable after completion
    quiz_name: Mapped[str] = mapped_column(String, nullable=False)
    is_running: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    allow_unknown_students: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    course: Mapped["Course"] = relationship(
        back_populates="quizzes",
        foreign_keys=[course_id]
    )

# The answers per student on quizzes per quizzes in courses
class QuizEntry(Base):
    pass