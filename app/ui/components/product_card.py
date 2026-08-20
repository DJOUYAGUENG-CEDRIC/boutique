import flet as ft

from app.ui import theme


def stat_card(titre: str, valeur: str, icon: str, variant: str = "default") -> ft.Container:
    couleur = {
        "danger": theme.DANGER,
        "warning": theme.WARNING,
        "success": theme.SUCCESS,
    }.get(variant, theme.PRIMARY)

    return theme.card(
        ft.Row(
            [
                ft.Container(
                    content=ft.Icon(icon, color=couleur, size=22),
                    bgcolor=theme.BACKGROUND,
                    border_radius=10,
                    padding=10,
                ),
                ft.Column(
                    [
                        ft.Text(titre, size=12, color=theme.TEXT_SECONDARY),
                        ft.Text(valeur, size=20, weight=ft.FontWeight.BOLD, color=theme.TEXT_PRIMARY),
                    ],
                    spacing=2,
                ),
            ],
            spacing=14,
        ),
    )
