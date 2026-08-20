import flet as ft

from app.services.stock_service import StockService
from app.ui import theme
from app.ui.components.data_table import empty_state
from app.ui.components.product_card import stat_card


def _liste_alertes(produits_alerte, message_vide: str, icon: str) -> ft.Control:
    if not produits_alerte:
        return empty_state(message_vide, icon)
    return ft.Column(
        [
            ft.Container(
                content=ft.Row(
                    [
                        ft.Text(p.nom, size=13, expand=True),
                        ft.Text(f"{p.quantite_stock:g}", size=13, color=theme.TEXT_SECONDARY),
                    ]
                ),
                padding=ft.padding.symmetric(vertical=6, horizontal=10),
                border=ft.border.only(bottom=ft.BorderSide(1, theme.BORDER)),
            )
            for p in produits_alerte[:8]
        ],
        spacing=0,
    )


def build_dashboard_view(stock_service: StockService) -> ft.Control:
    produits = stock_service.rechercher_produits("")
    stock_bas = stock_service.produits_stock_bas()
    peremption_proche = stock_service.produits_peremption_proche()

    return ft.Container(
        content=ft.Column(
            [
                theme.page_title("Tableau de bord"),
                ft.Row(
                    [
                        stat_card("Produits référencés", str(len(produits)), ft.Icons.INVENTORY_2_OUTLINED),
                        stat_card(
                            "Stock bas", str(len(stock_bas)), ft.Icons.WARNING_AMBER_OUTLINED,
                            variant="danger" if stock_bas else "success",
                        ),
                        stat_card(
                            "Péremption proche", str(len(peremption_proche)), ft.Icons.EVENT_BUSY_OUTLINED,
                            variant="warning" if peremption_proche else "success",
                        ),
                    ],
                    spacing=16,
                ),
                ft.Row(
                    [
                        ft.Container(
                            content=theme.card(
                                ft.Column(
                                    [
                                        theme.section_title("Produits en stock bas"),
                                        _liste_alertes(
                                            stock_bas, "Aucune alerte de stock bas.", ft.Icons.CHECK_CIRCLE_OUTLINE
                                        ),
                                    ],
                                    spacing=10,
                                )
                            ),
                            expand=True,
                        ),
                        ft.Container(
                            content=theme.card(
                                ft.Column(
                                    [
                                        theme.section_title("Péremption proche"),
                                        _liste_alertes(
                                            peremption_proche, "Aucun produit proche de la péremption.",
                                            ft.Icons.CHECK_CIRCLE_OUTLINE,
                                        ),
                                    ],
                                    spacing=10,
                                )
                            ),
                            expand=True,
                        ),
                    ],
                    spacing=16,
                ),
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=24,
        expand=True,
    )
