from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.db.base import Base


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(String(36), unique=True, nullable=False, index=True)
    is_anonymous = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    learning_paths = relationship("LearningPathModel", back_populates="user")
    profile = relationship("UserProfileModel", back_populates="user", uselist=False)


class UserProfileModel(Base):
    """User profile for learning path personalization."""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)
    skill_level = Column(String(50), nullable=True, default="beginner")
    learning_style = Column(String(50), nullable=True, default="hands-on")
    goals = Column(Text, nullable=True, default="")
    preferred_hours_per_week = Column(Integer, nullable=True, default=10)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("UserModel", back_populates="profile")


class LearningPathModel(Base):
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False, default="generated")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("UserModel", back_populates="learning_paths")
    stages = relationship("StageModel", back_populates="learning_path", cascade="all, delete-orphan",
                          order_by="StageModel.order")


class StageModel(Base):
    __tablename__ = "learning_stages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    learning_path_id = Column(Integer, ForeignKey("learning_paths.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False, default="")
    order = Column(Integer, nullable=False, default=0)

    learning_path = relationship("LearningPathModel", back_populates="stages")
    repositories = relationship("StageRepositoryModel", back_populates="stage", cascade="all, delete-orphan",
                                order_by="StageRepositoryModel.order")


class StageRepositoryModel(Base):
    __tablename__ = "stage_repositories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stage_id = Column(Integer, ForeignKey("learning_stages.id"), nullable=False)
    name = Column(String(255), nullable=False)
    order = Column(Integer, nullable=False, default=0)

    stage = relationship("StageModel", back_populates="repositories")


class RepositoryKnowledgeModel(Base):
    __tablename__ = "repository_knowledge"

    id = Column(Integer, primary_key=True, autoincrement=True)
    repository_full_name = Column(String(255), unique=True, nullable=False, index=True)
    github_updated_at = Column(String(50), nullable=True, default="")
    knowledge_generated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    domain = Column(String(255), nullable=True, default="")
    difficulty = Column(String(50), nullable=True, default="")
    skills = Column(Text, nullable=True, default="[]")
    core_concepts = Column(Text, nullable=True, default="[]")
    prerequisites = Column(Text, nullable=True, default="[]")
    learning_value = Column(String(50), nullable=True, default="")
    recommended_order = Column(Text, nullable=True, default="[]")
