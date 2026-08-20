from dataclasses import dataclass

import flet as ft


@dataclass(frozen=True)
class Route:
    key: str
    label: str
    icon: str
    disponible: bool = True


DASHBOARD = Route("dashboard", "Tableau de bord", ft.Icons.SPACE_DASHBOARD_OUTLINED)

STOCK_PRODUITS = Route("stock_produits", "Produits", ft.Icons.INVENTORY_2_OUTLINED)
STOCK_CATEGORIES = Route("stock_categories", "Catégories", ft.Icons.CATEGORY_OUTLINED)
STOCK_FOURNISSEURS = Route("stock_fournisseurs", "Fournisseurs", ft.Icons.LOCAL_SHIPPING_OUTLINED)
STOCK_MOUVEMENTS = Route("stock_mouvements", "Mouvements", ft.Icons.SWAP_VERT)

VENTE = Route("vente", "Ventes", ft.Icons.POINT_OF_SALE_OUTLINED, disponible=False)
CREDIT = Route("credit", "Crédits", ft.Icons.CREDIT_SCORE_OUTLINED, disponible=False)
RAPPORTS = Route("rapports", "Rapports", ft.Icons.BAR_CHART_OUTLINED, disponible=False)

GROUPES = [
    ("", [DASHBOARD]),
    ("STOCK", [STOCK_PRODUITS, STOCK_CATEGORIES, STOCK_FOURNISSEURS, STOCK_MOUVEMENTS]),
    ("", [VENTE, CREDIT, RAPPORTS]),
]
