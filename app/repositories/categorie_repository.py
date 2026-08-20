import sqlite3

from app.models.categorie import Categorie


class CategorieRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(self, categorie: Categorie) -> Categorie:
        cur = self._conn.execute(
            "INSERT INTO categorie (nom, categorie_parent_id) VALUES (?, ?)",
            (categorie.nom, categorie.categorie_parent_id),
        )
        self._conn.commit()
        categorie.id = cur.lastrowid
        return categorie

    def update(self, categorie: Categorie) -> None:
        self._conn.execute(
            "UPDATE categorie SET nom = ?, categorie_parent_id = ? WHERE id = ?",
            (categorie.nom, categorie.categorie_parent_id, categorie.id),
        )
        self._conn.commit()

    def delete(self, categorie_id: int) -> None:
        self._conn.execute("DELETE FROM categorie WHERE id = ?", (categorie_id,))
        self._conn.commit()

    def get_by_id(self, categorie_id: int) -> Categorie | None:
        row = self._conn.execute(
            "SELECT * FROM categorie WHERE id = ?", (categorie_id,)
        ).fetchone()
        return self._row_to_categorie(row) if row else None

    def list_all(self) -> list[Categorie]:
        rows = self._conn.execute("SELECT * FROM categorie ORDER BY nom").fetchall()
        return [self._row_to_categorie(row) for row in rows]

    def list_racines(self) -> list[Categorie]:
        rows = self._conn.execute(
            "SELECT * FROM categorie WHERE categorie_parent_id IS NULL ORDER BY nom"
        ).fetchall()
        return [self._row_to_categorie(row) for row in rows]

    def list_sous_categories(self, categorie_parent_id: int) -> list[Categorie]:
        rows = self._conn.execute(
            "SELECT * FROM categorie WHERE categorie_parent_id = ? ORDER BY nom",
            (categorie_parent_id,),
        ).fetchall()
        return [self._row_to_categorie(row) for row in rows]

    @staticmethod
    def _row_to_categorie(row: sqlite3.Row) -> Categorie:
        return Categorie(
            id=row["id"],
            nom=row["nom"],
            categorie_parent_id=row["categorie_parent_id"],
        )
