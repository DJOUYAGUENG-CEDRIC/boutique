from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class TypeMouvement(str, Enum):
    ENTREE = "ENTREE"
    SORTIE = "SORTIE"
    OUVERTURE = "OUVERTURE"
    RECOMPOSITION = "RECOMPOSITION"
    AJUSTEMENT = "AJUSTEMENT"
    PERTE = "PERTE"


@dataclass
class MouvementStock:
    id: int | None
    type: TypeMouvement
    quantite: float
    date: datetime
    produit_id: int
    utilisateur_id: int
    niveau_conditionnement_id: int | None = None
    motif: str | None = None
