from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Text, ForeignKey, UniqueConstraint
from app.storage.database import Base


def _now():
    return datetime.now(timezone.utc).isoformat()


class KnowledgePoint(Base):
    __tablename__ = "knowledge_points"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    parent_id = Column(String, ForeignKey("knowledge_points.id"), nullable=True)
    level = Column(Integer, default=1)
    keywords = Column(Text)
    created_at = Column(String, default=_now)
    updated_at = Column(String, default=_now)


class Question(Base):
    __tablename__ = "questions"

    id = Column(String, primary_key=True)
    knowledge_point_id = Column(String, ForeignKey("knowledge_points.id"), nullable=False)
    question_type = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    answer_json = Column(Text)
    options_json = Column(Text)
    score = Column(Integer, default=5)
    source = Column(String, default="manual")
    usage_count = Column(Integer, default=0)
    last_used_at = Column(String, nullable=True)
    tags_json = Column(Text)
    created_at = Column(String, default=_now)
    updated_at = Column(String, default=_now)


class Paper(Base):
    __tablename__ = "papers"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    exam_type = Column(String, nullable=True)
    total_score = Column(Integer, nullable=False)
    time_limit_minutes = Column(Integer, nullable=True)
    content_json = Column(Text, nullable=False)
    markdown = Column(Text, nullable=True)
    answer_markdown = Column(Text, nullable=True)
    question_ids_json = Column(Text, nullable=False)
    knowledge_coverage_json = Column(Text, nullable=True)
    difficulty_distribution_json = Column(Text, nullable=True)
    status = Column(String, default="saved")
    created_by = Column(String, nullable=True)
    created_at = Column(String, default=_now)
    updated_at = Column(String, default=_now)


class ExamTemplate(Base):
    __tablename__ = "exam_templates"

    id = Column(String, primary_key=True)
    exam_type = Column(String, nullable=False)
    variant = Column(String, nullable=False, default="default")
    template_json = Column(Text, nullable=False)
    knowledge_point_ids_json = Column(Text, nullable=False)
    is_active = Column(Integer, default=1)
    created_at = Column(String, default=_now)
    updated_at = Column(String, default=_now)

    __table_args__ = (UniqueConstraint("exam_type", "variant"),)


class TeacherProfile(Base):
    __tablename__ = "teacher_profiles"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, unique=True)
    name = Column(String, nullable=True)
    subject = Column(String, default="math")
    grade = Column(String, nullable=True)
    preferences_json = Column(Text, nullable=True)
    teaching_progress_json = Column(Text, nullable=True)
    created_at = Column(String, default=_now)
    updated_at = Column(String, default=_now)
