import sqlite3

from app.models.utilisateur import RoleUtilisateur, Utilisateur


class UtilisateurRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(self, utilisateur: Utilisateur) -> Utilisateur:
        cur = self._conn.execute(
            "INSERT INTO utilisateur (nom, identifiant, mot_de_passe, role) VALUES (?, ?, ?, ?)",
            (utilisateur.nom, utilisateur.identifiant, utilisateur.mot_de_passe, utilisateur.role.value),
        )
        self._conn.commit()
        utilisateur.id = cur.lastrowid
        return utilisateur

    def get_by_identifiant(self, identifiant: str) -> Utilisateur | None:
        row = self._conn.execute(
            "SELECT * FROM utilisateur WHERE identifiant = ?", (identifiant,)
        ).fetchone()
        return self._row_to_utilisateur(row) if row else None

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        row = self._conn.execute(
            "SELECT * FROM utilisateur WHERE id = ?", (utilisateur_id,)
        ).fetchone()
        return self._row_to_utilisateur(row) if row else None

    def list_all(self) -> list[Utilisateur]:
        rows = self._conn.execute("SELECT * FROM utilisateur ORDER BY nom").fetchall()
        return [self._row_to_utilisateur(row) for row in rows]

    def count(self) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM utilisateur").fetchone()[0]

    @staticmethod
    def _row_to_utilisateur(row: sqlite3.Row) -> Utilisateur:
        return Utilisateur(
            id=row["id"],
            nom=row["nom"],
            identifiant=row["identifiant"],
            mot_de_passe=row["mot_de_passe"],
            role=RoleUtilisateur(row["role"]),
        )
