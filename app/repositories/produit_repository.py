import sqlite3
from datetime import date

from app.models.niveau_conditionnement import NiveauConditionnement
from app.models.produit import Produit, TypeUnite


class ProduitRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    # --- Produit -----------------------------------------------------

    def add(self, produit: Produit) -> Produit:
        cur = self._conn.execute(
            """INSERT INTO produit
               (nom, code_barre, code_barre_genere, unite_vente, prix_achat,
                prix_vente, quantite_stock, seuil_alerte, date_peremption,
                stock_negatif_autorise, categorie_id, fournisseur_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            self._produit_params(produit),
        )
        self._conn.commit()
        produit.id = cur.lastrowid
        return produit

    def update(self, produit: Produit) -> None:
        self._conn.execute(
            """UPDATE produit SET
                 nom = ?, code_barre = ?, code_barre_genere = ?, unite_vente = ?,
                 prix_achat = ?, prix_vente = ?, quantite_stock = ?, seuil_alerte = ?,
                 date_peremption = ?, stock_negatif_autorise = ?, categorie_id = ?,
                 fournisseur_id = ?
               WHERE id = ?""",
            (*self._produit_params(produit), produit.id),
        )
        self._conn.commit()

    def delete(self, produit_id: int) -> None:
        self._conn.execute("DELETE FROM produit WHERE id = ?", (produit_id,))
        self._conn.commit()

    def get_by_id(self, produit_id: int) -> Produit | None:
        row = self._conn.execute("SELECT * FROM produit WHERE id = ?", (produit_id,)).fetchone()
        return self._row_to_produit(row) if row else None

    def get_by_code_barre(self, code_barre: str) -> Produit | None:
        row = self._conn.execute(
            "SELECT * FROM produit WHERE code_barre = ?", (code_barre,)
        ).fetchone()
        return self._row_to_produit(row) if row else None

    def list_all(self) -> list[Produit]:
        rows = self._conn.execute("SELECT * FROM produit ORDER BY nom").fetchall()
        return [self._row_to_produit(row) for row in rows]

    def search(self, terme: str) -> list[Produit]:
        rows = self._conn.execute(
            "SELECT * FROM produit WHERE nom LIKE ? OR code_barre LIKE ? ORDER BY nom",
            (f"%{terme}%", f"%{terme}%"),
        ).fetchall()
        return [self._row_to_produit(row) for row in rows]

    def list_stock_bas(self) -> list[Produit]:
        rows = self._conn.execute(
            "SELECT * FROM produit WHERE quantite_stock <= seuil_alerte ORDER BY nom"
        ).fetchall()
        return [self._row_to_produit(row) for row in rows]

    def list_peremption_ici(self, date_limite: date) -> list[Produit]:
        rows = self._conn.execute(
            """SELECT * FROM produit
               WHERE date_peremption IS NOT NULL AND date_peremption <= ?
               ORDER BY date_peremption""",
            (date_limite.isoformat(),),
        ).fetchall()
        return [self._row_to_produit(row) for row in rows]

    def code_barre_existe(self, code_barre: str) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM produit WHERE code_barre = ?", (code_barre,)
        ).fetchone()
        return row is not None

    # --- NiveauConditionnement (composition de Produit) ---------------

    def add_niveau(self, niveau: NiveauConditionnement) -> NiveauConditionnement:
        cur = self._conn.execute(
            """INSERT INTO niveau_conditionnement
               (produit_id, ordre, nom, facteur_conversion, prix_achat,
                prix_vente, quantite_stock, seuil_alerte)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                niveau.produit_id, niveau.ordre, niveau.nom, niveau.facteur_conversion,
                niveau.prix_achat, niveau.prix_vente, niveau.quantite_stock, niveau.seuil_alerte,
            ),
        )
        self._conn.commit()
        niveau.id = cur.lastrowid
        return niveau

    def update_niveau(self, niveau: NiveauConditionnement) -> None:
        self._conn.execute(
            """UPDATE niveau_conditionnement SET
                 nom = ?, facteur_conversion = ?, prix_achat = ?, prix_vente = ?,
                 quantite_stock = ?, seuil_alerte = ?
               WHERE id = ?""",
            (
                niveau.nom, niveau.facteur_conversion, niveau.prix_achat, niveau.prix_vente,
                niveau.quantite_stock, niveau.seuil_alerte, niveau.id,
            ),
        )
        self._conn.commit()

    def delete_niveau(self, niveau_id: int) -> None:
        self._conn.execute("DELETE FROM niveau_conditionnement WHERE id = ?", (niveau_id,))
        self._conn.commit()

    def get_niveau_by_id(self, niveau_id: int) -> NiveauConditionnement | None:
        row = self._conn.execute(
            "SELECT * FROM niveau_conditionnement WHERE id = ?", (niveau_id,)
        ).fetchone()
        return self._row_to_niveau(row) if row else None

    def list_niveaux(self, produit_id: int) -> list[NiveauConditionnement]:
        rows = self._conn.execute(
            "SELECT * FROM niveau_conditionnement WHERE produit_id = ? ORDER BY ordre",
            (produit_id,),
        ).fetchall()
        return [self._row_to_niveau(row) for row in rows]

    # --- Mapping -------------------------------------------------------

    @staticmethod
    def _produit_params(produit: Produit) -> tuple:
        return (
            produit.nom,
            produit.code_barre,
            int(produit.code_barre_genere),
            produit.unite_vente.value,
            produit.prix_achat,
            produit.prix_vente,
            produit.quantite_stock,
            produit.seuil_alerte,
            produit.date_peremption.isoformat() if produit.date_peremption else None,
            int(produit.stock_negatif_autorise),
            produit.categorie_id,
            produit.fournisseur_id,
        )

    @staticmethod
    def _row_to_produit(row: sqlite3.Row) -> Produit:
        date_peremption = row["date_peremption"]
        return Produit(
            id=row["id"],
            nom=row["nom"],
            code_barre=row["code_barre"],
            code_barre_genere=bool(row["code_barre_genere"]),
            unite_vente=TypeUnite(row["unite_vente"]),
            prix_achat=row["prix_achat"],
            prix_vente=row["prix_vente"],
            quantite_stock=row["quantite_stock"],
            seuil_alerte=row["seuil_alerte"],
            date_peremption=date.fromisoformat(date_peremption) if date_peremption else None,
            stock_negatif_autorise=bool(row["stock_negatif_autorise"]),
            categorie_id=row["categorie_id"],
            fournisseur_id=row["fournisseur_id"],
        )

    @staticmethod
    def _row_to_niveau(row: sqlite3.Row) -> NiveauConditionnement:
        return NiveauConditionnement(
            id=row["id"],
            produit_id=row["produit_id"],
            ordre=row["ordre"],
            nom=row["nom"],
            facteur_conversion=row["facteur_conversion"],
            prix_achat=row["prix_achat"],
            prix_vente=row["prix_vente"],
            quantite_stock=row["quantite_stock"],
            seuil_alerte=row["seuil_alerte"],
        )
