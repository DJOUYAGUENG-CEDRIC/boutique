from collections.abc import Callable

import flet as ft

from app.models.utilisateur import Utilisateur
from app.ui import theme
from app.ui.routes import GROUPES, Route


def _nav_item(route: Route, selected: bool, on_select: Callable[[str], None]) -> ft.Control:
    contenu = ft.Row(
        [
            ft.Icon(
                route.icon,
                size=20,
                color=theme.ON_PRIMARY if selected else theme.TEXT_SECONDARY,
            ),
            ft.Text(
                route.label,
                size=14,
                weight=ft.FontWeight.W_600 if selected else ft.FontWeight.NORMAL,
                color=theme.ON_PRIMARY if selected else theme.TEXT_PRIMARY,
                expand=True,
            ),
            ft.Container(
                content=ft.Text("bientôt", size=10, color=theme.TEXT_SECONDARY),
                visible=not route.disponible,
            ),
        ],
        spacing=10,
    )
    return ft.Container(
        content=contenu,
        padding=ft.padding.symmetric(vertical=10, horizontal=14),
        border_radius=theme.RADIUS,
        bgcolor=theme.PRIMARY if selected else None,
        on_click=(lambda _: on_select(route.key)) if route.disponible else None,
        ink=route.disponible,
        opacity=1 if route.disponible else 0.55,
    )


def build_sidebar(
    selected_key: str,
    on_select: Callable[[str], None],
    utilisateur: Utilisateur,
    on_logout: Callable[[], None],
) -> ft.Container:
    items: list[ft.Control] = [
        ft.Row(
            [
                ft.Icon(ft.Icons.STOREFRONT, color=theme.PRIMARY, size=28),
                ft.Text("Ma Boutique", size=18, weight=ft.FontWeight.BOLD, color=theme.TEXT_PRIMARY),
            ],
            spacing=10,
        ),
        ft.Container(height=8),
    ]

    for titre_groupe, routes in GROUPES:
        if titre_groupe:
            items.append(
                ft.Container(
                    content=ft.Text(
                        titre_groupe, size=11, weight=ft.FontWeight.BOLD, color=theme.TEXT_SECONDARY
                    ),
                    padding=ft.padding.only(left=14, top=12, bottom=4),
                )
            )
        for route in routes:
            items.append(_nav_item(route, route.key == selected_key, on_select))

    footer = ft.Container(
        content=ft.Row(
            [
                ft.CircleAvatar(content=ft.Text(utilisateur.nom[:1].upper()), bgcolor=theme.PRIMARY_DARK, color="white"),
                ft.Column(
                    [
                        ft.Text(utilisateur.nom, size=13, weight=ft.FontWeight.W_600),
                        ft.Text(utilisateur.role.value.capitalize(), size=11, color=theme.TEXT_SECONDARY),
                    ],
                    spacing=0,
                    expand=True,
                ),
                ft.IconButton(icon=ft.Icons.LOGOUT, tooltip="Déconnexion", on_click=lambda _: on_logout()),
            ],
            spacing=10,
        ),
        padding=14,
        border=ft.border.only(top=ft.BorderSide(1, theme.BORDER)),
    )

    return ft.Container(
        content=ft.Column(
            [
                ft.Container(content=ft.Column(items, spacing=4), padding=14, expand=True),
                footer,
            ],
            expand=True,
        ),
        width=250,
        bgcolor=theme.SURFACE,
        border=ft.border.only(right=ft.BorderSide(1, theme.BORDER)),
    )
