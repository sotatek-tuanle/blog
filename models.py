from dataclasses import dataclass
from typing import Optional


@dataclass
class Post:
    id: int
    title: str
    content: str
    author: str
    created_at: str

    @staticmethod
    def get_all(db) -> list["Post"]:
        rows = db.execute(
            "SELECT id, title, content, author, created_at FROM posts ORDER BY id DESC"
        ).fetchall()
        return [Post(**dict(row)) for row in rows]

    @staticmethod
    def get_by_id(db, post_id: int) -> Optional["Post"]:
        row = db.execute(
            "SELECT id, title, content, author, created_at FROM posts WHERE id = ?",
            (post_id,),
        ).fetchone()
        return Post(**dict(row)) if row else None

    @staticmethod
    def create(db, title: str, content: str, author: str) -> int:
        cursor = db.execute(
            "INSERT INTO posts (title, content, author) VALUES (?, ?, ?)",
            (title, content, author),
        )
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def update(db, post_id: int, title: str, content: str, author: str) -> None:
        db.execute(
            "UPDATE posts SET title = ?, content = ?, author = ? WHERE id = ?",
            (title, content, author, post_id),
        )
        db.commit()

    @staticmethod
    def delete(db, post_id: int) -> None:
        db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
        db.commit()
