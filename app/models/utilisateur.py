from dataclasses import dataclass
from enum import Enum


class RoleUtilisateur(str, Enum):
    GERANT = "GERANT"
    CAISSIER = "CAISSIER"


@dataclass
class Utilisateur:
    id: int | None
    nom: str
    identifiant: str
    mot_de_passe: str
    role: RoleUtilisateur

    @property
    def est_gerant(self) -> bool:
        return self.role == RoleUtilisateur.GERANT
