"""Apply the missing Todo model columns to the production Neon database.

Adds, if not already present:
  - todos.due_date   TIMESTAMP WITH TIME ZONE (nullable)
  - todos.priority_id INTEGER (nullable)
  - FK todos.priority_id -> priorities.id ON DELETE SET NULL

Idempotent: safe to run more than once.
"""
from sqlalchemy import create_engine, text

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)


def main() -> None:
    with engine.begin() as conn:
        # -- due_date -----------------------------------------------------
        has_due_date = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'todos' AND column_name = 'due_date'"
            )
        ).scalar()
        if not has_due_date:
            conn.execute(text("ALTER TABLE todos ADD COLUMN due_date TIMESTAMP WITH TIME ZONE"))
            print("+ Added column todos.due_date")
        else:
            print("= todos.due_date already exists, skipping")

        # -- priority_id --------------------------------------------------
        has_priority_id = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'todos' AND column_name = 'priority_id'"
            )
        ).scalar()
        if not has_priority_id:
            conn.execute(text("ALTER TABLE todos ADD COLUMN priority_id INTEGER"))
            print("+ Added column todos.priority_id")
        else:
            print("= todos.priority_id already exists, skipping")

        # -- FK constraint ------------------------------------------------
        has_fk = conn.execute(
            text(
                "SELECT 1 FROM pg_constraint "
                "WHERE conrelid = 'todos'::regclass AND conname = 'todos_priority_id_fkey'"
            )
        ).scalar()
        if not has_fk:
            conn.execute(
                text(
                    "ALTER TABLE todos ADD CONSTRAINT todos_priority_id_fkey "
                    "FOREIGN KEY (priority_id) REFERENCES priorities (id) ON DELETE SET NULL"
                )
            )
            print("+ Added FK todos_priority_id_fkey")
        else:
            print("= FK todos_priority_id_fkey already exists, skipping")


main()
