import flet as ft

from app.database.db import get_connection, init_db
from app.models.utilisateur import Utilisateur
from app.repositories.categorie_repository import CategorieRepository
from app.repositories.fournisseur_repository import FournisseurRepository
from app.repositories.mouvement_stock_repository import MouvementStockRepository
from app.repositories.produit_repository import ProduitRepository
from app.repositories.utilisateur_repository import UtilisateurRepository
from app.services.auth_service import AuthService
from app.services.barcode_service import BarcodeService
from app.services.stock_service import StockService
from app.ui import theme
from app.ui.components.sidebar import build_sidebar
from app.ui.routes import (
    DASHBOARD,
    STOCK_CATEGORIES,
    STOCK_FOURNISSEURS,
    STOCK_MOUVEMENTS,
    STOCK_PRODUITS,
)
from app.ui.views.dashboard_view import build_dashboard_view
from app.ui.views.login_view import build_login_view
from app.ui.views.stock.categories_view import build_categories_view
from app.ui.views.stock.fournisseurs_view import build_fournisseurs_view
from app.ui.views.stock.mouvements_view import build_mouvements_view
from app.ui.views.stock.produits_view import build_produits_view


def main(page: ft.Page) -> None:
    theme.apply_theme(page)
    init_db()
    conn = get_connection()

    utilisateur_repo = UtilisateurRepository(conn)
    categorie_repo = CategorieRepository(conn)
    fournisseur_repo = FournisseurRepository(conn)
    produit_repo = ProduitRepository(conn)
    mouvement_repo = MouvementStockRepository(conn)

    auth_service = AuthService(utilisateur_repo)
    stock_service = StockService(produit_repo, mouvement_repo)
    barcode_service = BarcodeService(produit_repo)

    etat = {"utilisateur": None, "route": DASHBOARD.key}

    def construire_vue(route_key: str, utilisateur: Utilisateur) -> ft.Control:
        if route_key == STOCK_PRODUITS.key:
            return build_produits_view(
                page, stock_service, categorie_repo, fournisseur_repo, barcode_service, utilisateur
            )
        if route_key == STOCK_CATEGORIES.key:
            return build_categories_view(page, categorie_repo)
        if route_key == STOCK_FOURNISSEURS.key:
            return build_fournisseurs_view(page, fournisseur_repo)
        if route_key == STOCK_MOUVEMENTS.key:
            return build_mouvements_view(page, stock_service, produit_repo, utilisateur_repo, utilisateur)
        return build_dashboard_view(stock_service)

    def naviguer(route_key: str) -> None:
        etat["route"] = route_key
        afficher_application()

    def deconnexion() -> None:
        etat["utilisateur"] = None
        etat["route"] = DASHBOARD.key
        afficher_connexion()

    def afficher_application() -> None:
        utilisateur = etat["utilisateur"]
        sidebar = build_sidebar(etat["route"], naviguer, utilisateur, deconnexion)
        vue = construire_vue(etat["route"], utilisateur)
        page.controls.clear()
        page.add(ft.Row([sidebar, ft.Container(content=vue, expand=True)], expand=True, spacing=0))
        page.update()

    def afficher_connexion() -> None:
        def on_success(utilisateur: Utilisateur) -> None:
            etat["utilisateur"] = utilisateur
            etat["route"] = DASHBOARD.key
            afficher_application()

        page.controls.clear()
        page.add(build_login_view(page, auth_service, on_success))
        page.update()

    afficher_connexion()


if __name__ == "__main__":
    ft.app(target=main)
