from datetime import date, datetime, timedelta

from app.config import MAX_NIVEAUX_CONDITIONNEMENT, SEUIL_ALERTE_PEREMPTION_JOURS
from app.models.mouvement_stock import MouvementStock, TypeMouvement
from app.models.niveau_conditionnement import NiveauConditionnement
from app.models.produit import Produit
from app.repositories.mouvement_stock_repository import MouvementStockRepository
from app.repositories.produit_repository import ProduitRepository


class StockService:
    def __init__(self, produit_repo: ProduitRepository, mouvement_repo: MouvementStockRepository):
        self._produit_repo = produit_repo
        self._mouvement_repo = mouvement_repo

    # --- Produit ---------------------------------------------------

    def creer_produit(self, produit: Produit) -> Produit:
        if produit.date_peremption is not None:
            raise ValueError(
                "Un produit ne peut pas avoir une date de péremption : "
                "seuls les produits sans niveaux de conditionnement en ont une."
            )
        return self._produit_repo.add(produit)

    def modifier_produit(self, produit: Produit) -> None:
        if produit.date_peremption is not None and self._produit_repo.list_niveaux(produit.id):
            raise ValueError(
                "Un produit avec des niveaux de conditionnement ne peut pas avoir de date de péremption."
            )
        self._produit_repo.update(produit)

    def supprimer_produit(self, produit_id: int) -> None:
        self._produit_repo.delete(produit_id)

    def rechercher_produits(self, terme: str) -> list[Produit]:
        return self._produit_repo.search(terme) if terme else self._produit_repo.list_all()

    def get_produit_by_code_barre(self, code_barre: str) -> Produit | None:
        return self._produit_repo.get_by_code_barre(code_barre)

    def produits_stock_bas(self) -> list[Produit]:
        return self._produit_repo.list_stock_bas()

    def produits_peremption_proche(self, jours: int = SEUIL_ALERTE_PEREMPTION_JOURS) -> list[Produit]:
        date_limite = date.today() + timedelta(days=jours)
        return self._produit_repo.list_peremption_ici(date_limite)

    # --- Niveaux de conditionnement ---------------------------------

    def list_niveaux(self, produit_id: int) -> list[NiveauConditionnement]:
        return self._produit_repo.list_niveaux(produit_id)

    def ajouter_niveau(
        self,
        produit_id: int,
        nom: str,
        facteur_conversion: int,
        prix_achat: float,
        prix_vente: float,
        seuil_alerte: float,
    ) -> NiveauConditionnement:
        produit = self._produit_repo.get_by_id(produit_id)
        if produit is None:
            raise ValueError("Produit introuvable.")
        if produit.date_peremption is not None:
            raise ValueError(
                "Impossible d'ajouter un niveau de conditionnement à un produit ayant une date de péremption."
            )
        niveaux = self._produit_repo.list_niveaux(produit_id)
        if len(niveaux) >= MAX_NIVEAUX_CONDITIONNEMENT:
            raise ValueError(f"Un produit ne peut pas avoir plus de {MAX_NIVEAUX_CONDITIONNEMENT} niveaux.")
        niveau = NiveauConditionnement(
            id=None,
            produit_id=produit_id,
            ordre=len(niveaux) + 1,
            nom=nom,
            facteur_conversion=facteur_conversion,
            prix_achat=prix_achat,
            prix_vente=prix_vente,
            quantite_stock=0,
            seuil_alerte=seuil_alerte,
        )
        return self._produit_repo.add_niveau(niveau)

    def supprimer_niveau(self, niveau_id: int) -> None:
        self._produit_repo.delete_niveau(niveau_id)

    def redefinir_facteur_conversion(self, niveau_id: int, nouveau_facteur: int) -> None:
        niveau = self._require_niveau(niveau_id)
        niveau.facteur_conversion = nouveau_facteur
        self._produit_repo.update_niveau(niveau)

    def ouvrir_niveau(self, niveau_id: int, quantite: float, utilisateur_id: int) -> None:
        niveau = self._require_niveau(niveau_id)
        produit = self._require_produit(niveau.produit_id)
        niveau_superieur = self._niveau_superieur(produit, niveau)

        disponible = produit.quantite_stock if niveau_superieur is None else niveau_superieur.quantite_stock
        if quantite <= 0:
            raise ValueError("La quantité à ouvrir doit être positive.")
        if disponible < quantite:
            raise ValueError("Stock insuffisant au niveau supérieur pour effectuer cette ouverture.")

        if niveau_superieur is None:
            produit.quantite_stock -= quantite
            self._produit_repo.update(produit)
        else:
            niveau_superieur.quantite_stock -= quantite
            self._produit_repo.update_niveau(niveau_superieur)

        niveau.quantite_stock += quantite * niveau.facteur_conversion
        self._produit_repo.update_niveau(niveau)

        self._enregistrer_mouvement(
            TypeMouvement.OUVERTURE, quantite, produit.id, utilisateur_id, niveau_id=niveau.id
        )

    def recomposer_niveau(self, niveau_id: int, quantite: float, utilisateur_id: int) -> None:
        niveau = self._require_niveau(niveau_id)
        produit = self._require_produit(niveau.produit_id)
        niveau_superieur = self._niveau_superieur(produit, niveau)

        quantite_consommee = quantite * niveau.facteur_conversion
        if quantite <= 0:
            raise ValueError("La quantité à recomposer doit être positive.")
        if niveau.quantite_stock < quantite_consommee:
            raise ValueError("Stock insuffisant à ce niveau pour effectuer cette recomposition.")

        niveau.quantite_stock -= quantite_consommee
        self._produit_repo.update_niveau(niveau)

        if niveau_superieur is None:
            produit.quantite_stock += quantite
            self._produit_repo.update(produit)
        else:
            niveau_superieur.quantite_stock += quantite
            self._produit_repo.update_niveau(niveau_superieur)

        self._enregistrer_mouvement(
            TypeMouvement.RECOMPOSITION, quantite, produit.id, utilisateur_id, niveau_id=niveau.id
        )

    # --- Mouvements génériques ---------------------------------------

    def enregistrer_entree(
        self, produit_id: int, quantite: float, utilisateur_id: int,
        niveau_id: int | None = None, motif: str | None = None,
    ) -> None:
        if quantite <= 0:
            raise ValueError("La quantité entrée doit être positive.")
        self._appliquer_delta(produit_id, niveau_id, quantite)
        self._enregistrer_mouvement(
            TypeMouvement.ENTREE, quantite, produit_id, utilisateur_id, niveau_id=niveau_id, motif=motif
        )

    def enregistrer_perte(
        self, produit_id: int, quantite: float, motif: str, utilisateur_id: int,
        niveau_id: int | None = None,
    ) -> None:
        if not motif or not motif.strip():
            raise ValueError("Le motif est obligatoire pour enregistrer une perte.")
        if quantite <= 0:
            raise ValueError("La quantité perdue doit être positive.")
        disponible = self._quantite_disponible(produit_id, niveau_id)
        if disponible < quantite:
            raise ValueError("La quantité perdue dépasse le stock disponible.")
        self._appliquer_delta(produit_id, niveau_id, -quantite)
        self._enregistrer_mouvement(
            TypeMouvement.PERTE, quantite, produit_id, utilisateur_id, niveau_id=niveau_id, motif=motif
        )

    def ajuster_stock(
        self, produit_id: int, nouvelle_quantite: float, motif: str, utilisateur_id: int,
        niveau_id: int | None = None,
    ) -> None:
        if not motif or not motif.strip():
            raise ValueError("Le motif est obligatoire pour un ajustement de stock.")
        disponible = self._quantite_disponible(produit_id, niveau_id)
        delta = nouvelle_quantite - disponible
        if delta == 0:
            return
        self._appliquer_delta(produit_id, niveau_id, delta)
        self._enregistrer_mouvement(
            TypeMouvement.AJUSTEMENT, delta, produit_id, utilisateur_id, niveau_id=niveau_id, motif=motif
        )

    def historique_mouvements(self, produit_id: int) -> list[MouvementStock]:
        return self._mouvement_repo.list_for_produit(produit_id)

    def mouvements_recents(self, limite: int = 200) -> list[MouvementStock]:
        return self._mouvement_repo.list_recents(limite)

    # --- Aides internes -----------------------------------------------

    def _require_produit(self, produit_id: int) -> Produit:
        produit = self._produit_repo.get_by_id(produit_id)
        if produit is None:
            raise ValueError("Produit introuvable.")
        return produit

    def _require_niveau(self, niveau_id: int) -> NiveauConditionnement:
        niveau = self._produit_repo.get_niveau_by_id(niveau_id)
        if niveau is None:
            raise ValueError("Niveau de conditionnement introuvable.")
        return niveau

    def _niveau_superieur(
        self, produit: Produit, niveau: NiveauConditionnement
    ) -> NiveauConditionnement | None:
        if niveau.ordre == 1:
            return None
        niveaux = self._produit_repo.list_niveaux(produit.id)
        for candidat in niveaux:
            if candidat.ordre == niveau.ordre - 1:
                return candidat
        raise ValueError("Niveau supérieur introuvable dans la hiérarchie de conditionnement.")

    def _quantite_disponible(self, produit_id: int, niveau_id: int | None) -> float:
        if niveau_id is None:
            return self._require_produit(produit_id).quantite_stock
        return self._require_niveau(niveau_id).quantite_stock

    def _appliquer_delta(self, produit_id: int, niveau_id: int | None, delta: float) -> None:
        if niveau_id is None:
            produit = self._require_produit(produit_id)
            produit.quantite_stock += delta
            self._produit_repo.update(produit)
        else:
            niveau = self._require_niveau(niveau_id)
            niveau.quantite_stock += delta
            self._produit_repo.update_niveau(niveau)

    def _enregistrer_mouvement(
        self, type_mouvement: TypeMouvement, quantite: float, produit_id: int,
        utilisateur_id: int, niveau_id: int | None = None, motif: str | None = None,
    ) -> None:
        self._mouvement_repo.add(
            MouvementStock(
                id=None,
                type=type_mouvement,
                quantite=quantite,
                date=datetime.now(),
                produit_id=produit_id,
                niveau_conditionnement_id=niveau_id,
                utilisateur_id=utilisateur_id,
                motif=motif,
            )
        )
