import flet as ft

from app.models.fournisseur import Fournisseur
from app.repositories.fournisseur_repository import FournisseurRepository
from app.ui import theme
from app.ui.components.data_table import empty_state, styled_data_table


def build_fournisseurs_view(page: ft.Page, fournisseur_repo: FournisseurRepository) -> ft.Control:
    contenu = ft.Column(spacing=16, expand=True)

    def ouvrir_formulaire(_, fournisseur: Fournisseur | None = None) -> None:
        champ_nom = ft.TextField(label="Nom du fournisseur", value=fournisseur.nom if fournisseur else "")
        champ_tel = ft.TextField(label="Téléphone", value=fournisseur.telephone if fournisseur else "")
        champ_adresse = ft.TextField(label="Adresse", value=fournisseur.adresse if fournisseur else "")
        erreur = ft.Text("", color=theme.DANGER, size=12, visible=False)

        def enregistrer(_):
            if not champ_nom.value or not champ_nom.value.strip():
                erreur.value = "Le nom est obligatoire."
                erreur.visible = True
                page.update()
                return
            if fournisseur is None:
                fournisseur_repo.add(
                    Fournisseur(id=None, nom=champ_nom.value.strip(),
                                 telephone=champ_tel.value or None, adresse=champ_adresse.value or None)
                )
            else:
                fournisseur.nom = champ_nom.value.strip()
                fournisseur.telephone = champ_tel.value or None
                fournisseur.adresse = champ_adresse.value or None
                fournisseur_repo.update(fournisseur)
            page.close(dialog)
            rafraichir()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Modifier le fournisseur" if fournisseur else "Nouveau fournisseur"),
            content=ft.Column([champ_nom, champ_tel, champ_adresse, erreur], tight=True, spacing=10, width=380),
            actions=[
                ft.TextButton("Annuler", on_click=lambda _: page.close(dialog)),
                ft.FilledButton("Enregistrer", on_click=enregistrer),
            ],
        )
        page.open(dialog)

    def supprimer(fournisseur: Fournisseur) -> None:
        def confirmer(_):
            fournisseur_repo.delete(fournisseur.id)
            page.close(dialog)
            rafraichir()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Supprimer le fournisseur ?"),
            content=ft.Text(f"« {fournisseur.nom} » sera définitivement supprimé."),
            actions=[
                ft.TextButton("Annuler", on_click=lambda _: page.close(dialog)),
                ft.FilledButton("Supprimer", bgcolor=theme.DANGER, color="white", on_click=confirmer),
            ],
        )
        page.open(dialog)

    def rafraichir() -> None:
        fournisseurs = fournisseur_repo.list_all()
        if not fournisseurs:
            corps = empty_state("Aucun fournisseur enregistré pour le moment.", ft.Icons.LOCAL_SHIPPING_OUTLINED)
        else:
            lignes = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(f.nom)),
                        ft.DataCell(ft.Text(f.telephone or "-")),
                        ft.DataCell(ft.Text(f.adresse or "-")),
                        ft.DataCell(
                            ft.Row(
                                [
                                    ft.IconButton(ft.Icons.EDIT_OUTLINED, tooltip="Modifier",
                                                  on_click=lambda e, four=f: ouvrir_formulaire(e, four)),
                                    ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip="Supprimer", icon_color=theme.DANGER,
                                                  on_click=lambda _, four=f: supprimer(four)),
                                ],
                                spacing=0,
                            )
                        ),
                    ]
                )
                for f in fournisseurs
            ]
            corps = styled_data_table(["Nom", "Téléphone", "Adresse", "Actions"], lignes)

        contenu.controls = [
            ft.Row(
                [
                    theme.page_title("Fournisseurs"),
                    ft.FilledButton("Nouveau fournisseur", icon=ft.Icons.ADD, on_click=ouvrir_formulaire),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            corps,
        ]
        page.update()

    rafraichir()
    return ft.Container(content=contenu, padding=24, expand=True)
