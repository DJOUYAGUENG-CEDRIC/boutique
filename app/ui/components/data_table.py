import flet as ft

from app.ui import theme


def styled_data_table(colonnes: list[str], lignes: list[ft.DataRow]) -> ft.DataTable:
    return ft.DataTable(
        columns=[ft.DataColumn(ft.Text(c, weight=ft.FontWeight.W_600, size=12)) for c in colonnes],
        rows=lignes,
        heading_row_color=theme.BACKGROUND,
        heading_row_height=44,
        data_row_min_height=48,
        data_row_max_height=56,
        column_spacing=24,
        divider_thickness=1,
        border=ft.border.all(1, theme.BORDER),
        border_radius=theme.RADIUS,
        vertical_lines=ft.BorderSide(0, "transparent"),
        horizontal_lines=ft.BorderSide(1, theme.BORDER),
    )


def empty_state(message: str, icon: str = ft.Icons.INBOX_OUTLINED) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(icon, size=40, color=theme.TEXT_SECONDARY),
                ft.Text(message, color=theme.TEXT_SECONDARY, size=13),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        alignment=ft.alignment.center,
        padding=40,
    )
