from dataclasses import dataclass
from datetime import date
from enum import Enum


class TypeUnite(str, Enum):
    UNITE = "UNITE"
    POIDS_VOLUME = "POIDS_VOLUME"


@dataclass
class Produit:
    id: int | None
    nom: str
    code_barre: str
    code_barre_genere: bool
    unite_vente: TypeUnite
    prix_achat: float
    prix_vente: float
    quantite_stock: float
    seuil_alerte: float
    categorie_id: int
    fournisseur_id: int | None = None
    date_peremption: date | None = None
    stock_negatif_autorise: bool = False

    @property
    def stock_bas(self) -> bool:
        return self.quantite_stock <= self.seuil_alerte
