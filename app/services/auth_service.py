import hashlib
import os

from app.models.utilisateur import RoleUtilisateur, Utilisateur
from app.repositories.utilisateur_repository import UtilisateurRepository


def _hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}${digest.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    salt_hex, _ = stored.split("$", 1)
    return _hash_password(password, bytes.fromhex(salt_hex)) == stored


class AuthService:
    def __init__(self, utilisateur_repo: UtilisateurRepository):
        self._repo = utilisateur_repo

    def aucun_utilisateur(self) -> bool:
        return self._repo.count() == 0

    def creer_premier_gerant(self, nom: str, identifiant: str, mot_de_passe: str) -> Utilisateur:
        utilisateur = Utilisateur(
            id=None,
            nom=nom,
            identifiant=identifiant,
            mot_de_passe=_hash_password(mot_de_passe),
            role=RoleUtilisateur.GERANT,
        )
        return self._repo.add(utilisateur)

    def creer_utilisateur(
        self, nom: str, identifiant: str, mot_de_passe: str, role: RoleUtilisateur
    ) -> Utilisateur:
        utilisateur = Utilisateur(
            id=None,
            nom=nom,
            identifiant=identifiant,
            mot_de_passe=_hash_password(mot_de_passe),
            role=role,
        )
        return self._repo.add(utilisateur)

    def se_connecter(self, identifiant: str, mot_de_passe: str) -> Utilisateur | None:
        utilisateur = self._repo.get_by_identifiant(identifiant)
        if utilisateur is None or not _verify_password(mot_de_passe, utilisateur.mot_de_passe):
            return None
        return utilisateur
