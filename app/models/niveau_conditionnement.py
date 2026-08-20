from dataclasses import dataclass


@dataclass
class NiveauConditionnement:
    id: int | None
    produit_id: int
    ordre: int
    nom: str
    facteur_conversion: int
    prix_achat: float
    prix_vente: float
    quantite_stock: float
    seuil_alerte: float

    @property
    def stock_bas(self) -> bool:
        return self.quantite_stock <= self.seuil_alerte
