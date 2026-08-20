import flet as ft

from app.models.categorie import Categorie
from app.repositories.categorie_repository import CategorieRepository
from app.ui import theme
from app.ui.components.data_table import empty_state, styled_data_table


def build_categories_view(page: ft.Page, categorie_repo: CategorieRepository) -> ft.Control:
    contenu = ft.Column(spacing=16, expand=True)

    def nom_parent(categorie: Categorie, toutes: list[Categorie]) -> str:
        if categorie.categorie_parent_id is None:
            return "-"
        parent = next((c for c in toutes if c.id == categorie.categorie_parent_id), None)
        return parent.nom if parent else "-"

    def ouvrir_formulaire(_, categorie: Categorie | None = None) -> None:
        toutes = categorie_repo.list_all()
        options_parent = [ft.dropdown.Option(key="", text="Aucune (catégorie racine)")] + [
            ft.dropdown.Option(key=str(c.id), text=c.nom) for c in toutes if categorie is None or c.id != categorie.id
        ]
        champ_nom = ft.TextField(label="Nom de la catégorie", value=categorie.nom if categorie else "")
        champ_parent = ft.Dropdown(
            label="Catégorie parente (optionnel)",
            options=options_parent,
            value=str(categorie.categorie_parent_id) if categorie and categorie.categorie_parent_id else "",
        )
        erreur = ft.Text("", color=theme.DANGER, size=12, visible=False)

        def enregistrer(_):
            if not champ_nom.value or not champ_nom.value.strip():
                erreur.value = "Le nom est obligatoire."
                erreur.visible = True
                page.update()
                return
            parent_id = int(champ_parent.value) if champ_parent.value else None
            if categorie is None:
                categorie_repo.add(Categorie(id=None, nom=champ_nom.value.strip(), categorie_parent_id=parent_id))
            else:
                categorie.nom = champ_nom.value.strip()
                categorie.categorie_parent_id = parent_id
                categorie_repo.update(categorie)
            page.close(dialog)
            rafraichir()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Modifier la catégorie" if categorie else "Nouvelle catégorie"),
            content=ft.Column([champ_nom, champ_parent, erreur], tight=True, spacing=10, width=380),
            actions=[
                ft.TextButton("Annuler", on_click=lambda _: page.close(dialog)),
                ft.FilledButton("Enregistrer", on_click=enregistrer),
            ],
        )
        page.open(dialog)

    def supprimer(categorie: Categorie) -> None:
        def confirmer(_):
            categorie_repo.delete(categorie.id)
            page.close(dialog)
            rafraichir()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Supprimer la catégorie ?"),
            content=ft.Text(f"« {categorie.nom} » sera définitivement supprimée."),
            actions=[
                ft.TextButton("Annuler", on_click=lambda _: page.close(dialog)),
                ft.FilledButton("Supprimer", bgcolor=theme.DANGER, color="white", on_click=confirmer),
            ],
        )
        page.open(dialog)

    def rafraichir() -> None:
        toutes = categorie_repo.list_all()
        if not toutes:
            corps = empty_state("Aucune catégorie enregistrée pour le moment.", ft.Icons.CATEGORY_OUTLINED)
        else:
            lignes = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(c.nom)),
                        ft.DataCell(ft.Text(nom_parent(c, toutes))),
                        ft.DataCell(
                            ft.Row(
                                [
                                    ft.IconButton(ft.Icons.EDIT_OUTLINED, tooltip="Modifier",
                                                  on_click=lambda e, cat=c: ouvrir_formulaire(e, cat)),
                                    ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip="Supprimer", icon_color=theme.DANGER,
                                                  on_click=lambda _, cat=c: supprimer(cat)),
                                ],
                                spacing=0,
                            )
                        ),
                    ]
                )
                for c in toutes
            ]
            corps = styled_data_table(["Nom", "Catégorie parente", "Actions"], lignes)

        contenu.controls = [
            ft.Row(
                [
                    theme.page_title("Catégories"),
                    ft.FilledButton("Nouvelle catégorie", icon=ft.Icons.ADD, on_click=ouvrir_formulaire),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            corps,
        ]
        page.update()

    rafraichir()
    return ft.Container(content=contenu, padding=24, expand=True)
