import secrets

from app.repositories.produit_repository import ProduitRepository

PREFIXE_INTERNE = "20"


def _chiffre_cle_ean13(douze_chiffres: str) -> str:
    total = 0
    for index, char in enumerate(douze_chiffres):
        chiffre = int(char)
        total += chiffre if index % 2 == 0 else chiffre * 3
    return str((10 - (total % 10)) % 10)


class BarcodeService:
    def __init__(self, produit_repo: ProduitRepository):
        self._produit_repo = produit_repo

    def generer_code_barre(self) -> str:
        for _ in range(50):
            suffixe = f"{secrets.randbelow(10_000_000_000):010d}"
            douze_chiffres = PREFIXE_INTERNE + suffixe
            code = douze_chiffres + _chiffre_cle_ean13(douze_chiffres)
            if not self._produit_repo.code_barre_existe(code):
                return code
        raise RuntimeError("Impossible de générer un code-barres unique.")
