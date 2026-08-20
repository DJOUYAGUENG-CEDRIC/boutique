import sqlite3

from app.models.fournisseur import Fournisseur


class FournisseurRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(self, fournisseur: Fournisseur) -> Fournisseur:
        cur = self._conn.execute(
            "INSERT INTO fournisseur (nom, telephone, adresse) VALUES (?, ?, ?)",
            (fournisseur.nom, fournisseur.telephone, fournisseur.adresse),
        )
        self._conn.commit()
        fournisseur.id = cur.lastrowid
        return fournisseur

    def update(self, fournisseur: Fournisseur) -> None:
        self._conn.execute(
            "UPDATE fournisseur SET nom = ?, telephone = ?, adresse = ? WHERE id = ?",
            (fournisseur.nom, fournisseur.telephone, fournisseur.adresse, fournisseur.id),
        )
        self._conn.commit()

    def delete(self, fournisseur_id: int) -> None:
        self._conn.execute("DELETE FROM fournisseur WHERE id = ?", (fournisseur_id,))
        self._conn.commit()

    def get_by_id(self, fournisseur_id: int) -> Fournisseur | None:
        row = self._conn.execute(
            "SELECT * FROM fournisseur WHERE id = ?", (fournisseur_id,)
        ).fetchone()
        return self._row_to_fournisseur(row) if row else None

    def list_all(self) -> list[Fournisseur]:
        rows = self._conn.execute("SELECT * FROM fournisseur ORDER BY nom").fetchall()
        return [self._row_to_fournisseur(row) for row in rows]

    @staticmethod
    def _row_to_fournisseur(row: sqlite3.Row) -> Fournisseur:
        return Fournisseur(
            id=row["id"],
            nom=row["nom"],
            telephone=row["telephone"],
            adresse=row["adresse"],
        )
