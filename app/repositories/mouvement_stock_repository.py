import sqlite3
from datetime import datetime

from app.models.mouvement_stock import MouvementStock, TypeMouvement


class MouvementStockRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(self, mouvement: MouvementStock) -> MouvementStock:
        cur = self._conn.execute(
            """INSERT INTO mouvement_stock
               (type, quantite, date, motif, produit_id, niveau_conditionnement_id, utilisateur_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                mouvement.type.value,
                mouvement.quantite,
                mouvement.date.isoformat(),
                mouvement.motif,
                mouvement.produit_id,
                mouvement.niveau_conditionnement_id,
                mouvement.utilisateur_id,
            ),
        )
        self._conn.commit()
        mouvement.id = cur.lastrowid
        return mouvement

    def list_for_produit(self, produit_id: int) -> list[MouvementStock]:
        rows = self._conn.execute(
            "SELECT * FROM mouvement_stock WHERE produit_id = ? ORDER BY date DESC",
            (produit_id,),
        ).fetchall()
        return [self._row_to_mouvement(row) for row in rows]

    def list_recents(self, limite: int = 200) -> list[MouvementStock]:
        rows = self._conn.execute(
            "SELECT * FROM mouvement_stock ORDER BY date DESC LIMIT ?", (limite,)
        ).fetchall()
        return [self._row_to_mouvement(row) for row in rows]

    def list_pertes_entre(self, debut: datetime, fin: datetime) -> list[MouvementStock]:
        rows = self._conn.execute(
            """SELECT * FROM mouvement_stock
               WHERE type = 'PERTE' AND date BETWEEN ? AND ?
               ORDER BY date DESC""",
            (debut.isoformat(), fin.isoformat()),
        ).fetchall()
        return [self._row_to_mouvement(row) for row in rows]

    @staticmethod
    def _row_to_mouvement(row: sqlite3.Row) -> MouvementStock:
        return MouvementStock(
            id=row["id"],
            type=TypeMouvement(row["type"]),
            quantite=row["quantite"],
            date=datetime.fromisoformat(row["date"]),
            motif=row["motif"],
            produit_id=row["produit_id"],
            niveau_conditionnement_id=row["niveau_conditionnement_id"],
            utilisateur_id=row["utilisateur_id"],
        )
