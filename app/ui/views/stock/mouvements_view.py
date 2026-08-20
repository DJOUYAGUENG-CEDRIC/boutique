import flet as ft

from app.models.utilisateur import Utilisateur
from app.repositories.produit_repository import ProduitRepository
from app.repositories.utilisateur_repository import UtilisateurRepository
from app.services.stock_service import StockService
from app.ui import theme
from app.ui.components.data_table import empty_state, styled_data_table
from app.utils.formatters import format_datetime
from app.utils.validators import parse_nombre

_LABELS_TYPE = {
    "ENTREE": ("Entrée", "success"),
    "SORTIE": ("Sortie", "danger"),
    "OUVERTURE": ("Ouverture", "warning"),
    "RECOMPOSITION": ("Recomposition", "warning"),
    "AJUSTEMENT": ("Ajustement", "default"),
    "PERTE": ("Perte", "danger"),
}


def build_mouvements_view(
    page: ft.Page,
    stock_service: StockService,
    produit_repo: ProduitRepository,
    utilisateur_repo: UtilisateurRepository,
    utilisateur_courant: Utilisateur,
) -> ft.Control:
    contenu = ft.Column(spacing=16, expand=True)

    def ouvrir_formulaire_perte(_) -> None:
        produits = produit_repo.list_all()
        champ_produit = ft.Dropdown(
            label="Produit",
            options=[ft.dropdown.Option(key=str(p.id), text=p.nom) for p in produits],
        )
        champ_niveau = ft.Dropdown(label="Niveau (optionnel)", options=[], disabled=True)
        champ_quantite = ft.TextField(label="Quantité perdue")
        champ_motif = ft.TextField(label="Motif (périmé, cassé, volé, offert...)")
        erreur = ft.Text("", color=theme.DANGER, size=12, visible=False)

        def produit_change(_):
            produit_id = int(champ_produit.value) if champ_produit.value else None
            niveaux = stock_service.list_niveaux(produit_id) if produit_id else []
            champ_niveau.options = [ft.dropdown.Option(key="", text="Niveau de base du produit")] + [
                ft.dropdown.Option(key=str(n.id), text=n.nom) for n in niveaux
            ]
            champ_niveau.value = ""
            champ_niveau.disabled = not niveaux
            page.update()

        champ_produit.on_change = produit_change

        def enregistrer(_):
            if not champ_produit.value:
                erreur.value = "Sélectionnez un produit."
                erreur.visible = True
                page.update()
                return
            quantite = parse_nombre(champ_quantite.value or "")
            if quantite is None or quantite <= 0:
                erreur.value = "Quantité invalide."
                erreur.visible = True
                page.update()
                return
            try:
                stock_service.enregistrer_perte(
                    produit_id=int(champ_produit.value),
                    quantite=quantite,
                    motif=champ_motif.value or "",
                    utilisateur_id=utilisateur_courant.id,
                    niveau_id=int(champ_niveau.value) if champ_niveau.value else None,
                )
            except ValueError as exc:
                erreur.value = str(exc)
                erreur.visible = True
                page.update()
                return
            page.close(dialog)
            rafraichir()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Enregistrer une perte / casse"),
            content=ft.Column(
                [champ_produit, champ_niveau, champ_quantite, champ_motif, erreur],
                tight=True, spacing=10, width=380,
            ),
            actions=[
                ft.TextButton("Annuler", on_click=lambda _: page.close(dialog)),
                ft.FilledButton("Enregistrer", bgcolor=theme.DANGER, color="white", on_click=enregistrer),
            ],
        )
        page.open(dialog)

    def rafraichir() -> None:
        mouvements = stock_service.mouvements_recents()
        if not mouvements:
            corps = empty_state("Aucun mouvement de stock enregistré.", ft.Icons.SWAP_VERT)
        else:
            produits_cache = {p.id: p for p in produit_repo.list_all()}
            utilisateurs_cache = {u.id: u for u in utilisateur_repo.list_all()}
            lignes = []
            for m in mouvements:
                produit = produits_cache.get(m.produit_id)
                utilisateur = utilisateurs_cache.get(m.utilisateur_id)
                label, variant = _LABELS_TYPE.get(m.type.value, (m.type.value, "default"))
                couleur = {"success": theme.SUCCESS, "danger": theme.DANGER, "warning": theme.WARNING}.get(
                    variant, theme.TEXT_PRIMARY
                )
                lignes.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(format_datetime(m.date), size=12)),
                            ft.DataCell(ft.Text(label, color=couleur, weight=ft.FontWeight.W_600, size=12)),
                            ft.DataCell(ft.Text(produit.nom if produit else "-")),
                            ft.DataCell(ft.Text(f"{m.quantite:g}")),
                            ft.DataCell(ft.Text(m.motif or "-", size=12)),
                            ft.DataCell(ft.Text(utilisateur.nom if utilisateur else "-", size=12)),
                        ]
                    )
                )
            corps = styled_data_table(
                ["Date", "Type", "Produit", "Quantité", "Motif", "Utilisateur"], lignes
            )

        contenu.controls = [
            ft.Row(
                [
                    theme.page_title("Mouvements de stock"),
                    ft.FilledButton(
                        "Enregistrer une perte", icon=ft.Icons.REMOVE_CIRCLE_OUTLINE,
                        bgcolor=theme.DANGER, color="white", on_click=ouvrir_formulaire_perte,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            corps,
        ]
        page.update()

    rafraichir()
    return ft.Container(content=contenu, padding=24, expand=True)
