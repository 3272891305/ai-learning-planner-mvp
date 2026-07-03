"""Create initial database tables

Revision ID: 0001
Revises: None
Create Date: 2026-07-02
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --- users ---
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("uuid", sa.String(36), nullable=False),
        sa.Column("is_anonymous", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("uuid"),
    )
    op.create_index("ix_users_uuid", "users", ["uuid"], unique=True)

    # --- user_profiles ---
    op.create_table(
        "user_profiles",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("skill_level", sa.String(50), nullable=True),
        sa.Column("learning_style", sa.String(50), nullable=True),
        sa.Column("goals", sa.Text(), nullable=True),
        sa.Column("preferred_hours_per_week", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_user_profiles_user_id"),
        sa.UniqueConstraint("user_id", name="uq_user_profiles_user_id"),
    )
    op.create_index("ix_user_profiles_user_id", "user_profiles", ["user_id"], unique=True)

    # --- learning_paths ---
    op.create_table(
        "learning_paths",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("status", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_learning_paths_user_id"),
    )
    op.create_index("ix_learning_paths_user_id", "learning_paths", ["user_id"])

    # --- learning_stages ---
    op.create_table(
        "learning_stages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("learning_path_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("order", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["learning_path_id"], ["learning_paths.id"],
            name="fk_learning_stages_learning_path_id",
        ),
    )

    # --- stage_repositories ---
    op.create_table(
        "stage_repositories",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("stage_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("order", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["stage_id"], ["learning_stages.id"],
            name="fk_stage_repositories_stage_id",
        ),
    )

    # --- repository_knowledge ---
    op.create_table(
        "repository_knowledge",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("repository_full_name", sa.String(255), nullable=False),
        sa.Column("github_updated_at", sa.String(50), nullable=True),
        sa.Column("knowledge_generated_at", sa.DateTime(), nullable=True),
        sa.Column("domain", sa.String(255), nullable=True),
        sa.Column("difficulty", sa.String(50), nullable=True),
        sa.Column("skills", sa.Text(), nullable=True),
        sa.Column("core_concepts", sa.Text(), nullable=True),
        sa.Column("prerequisites", sa.Text(), nullable=True),
        sa.Column("learning_value", sa.String(50), nullable=True),
        sa.Column("recommended_order", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "repository_full_name", name="uq_repository_knowledge_repository_full_name",
        ),
    )
    op.create_index(
        "ix_repository_knowledge_repository_full_name",
        "repository_knowledge",
        ["repository_full_name"],
        unique=True,
    )


def downgrade() -> None:
    # Drop in reverse dependency order
    op.drop_index("ix_repository_knowledge_repository_full_name", table_name="repository_knowledge")
    op.drop_table("repository_knowledge")
    op.drop_table("stage_repositories")
    op.drop_table("learning_stages")
    op.drop_index("ix_learning_paths_user_id", table_name="learning_paths")
    op.drop_table("learning_paths")
    op.drop_index("ix_user_profiles_user_id", table_name="user_profiles")
    op.drop_table("user_profiles")
    op.drop_index("ix_users_uuid", table_name="users")
    op.drop_table("users")
