from datetime import date, datetime

import flet as ft

from app.models.produit import Produit, TypeUnite
from app.models.utilisateur import Utilisateur
from app.repositories.categorie_repository import CategorieRepository
from app.repositories.fournisseur_repository import FournisseurRepository
from app.services.barcode_service import BarcodeService
from app.services.stock_service import StockService
from app.ui import theme
from app.ui.components.alert_badge import alert_badge
from app.ui.components.data_table import empty_state, styled_data_table
from app.utils.formatters import format_montant
from app.utils.validators import parse_entier, parse_nombre


def build_produits_view(
    page: ft.Page,
    stock_service: StockService,
    categorie_repo: CategorieRepository,
    fournisseur_repo: FournisseurRepository,
    barcode_service: BarcodeService,
    utilisateur_courant: Utilisateur,
) -> ft.Control:
    contenu = ft.Column(spacing=16, expand=True)
    champ_recherche = ft.TextField(
        hint_text="Rechercher un produit (nom ou code-barres)...",
        prefix_icon=ft.Icons.SEARCH,
        width=340,
        on_change=lambda _: rafraichir(),
        dense=True,
    )

    # ------------------------------------------------------------------
    # Formulaire produit (création / modification)
    # ------------------------------------------------------------------

    def ouvrir_formulaire_produit(_, produit: Produit | None = None) -> None:
        categories = categorie_repo.list_all()
        fournisseurs = fournisseur_repo.list_all()
        if not categories:
            page.open(
                ft.SnackBar(ft.Text("Créez d'abord au moins une catégorie."), bgcolor=theme.WARNING)
            )
            return
        a_niveaux = bool(produit and stock_service.list_niveaux(produit.id))

        champ_nom = ft.TextField(label="Nom du produit", value=produit.nom if produit else "", expand=True)
        champ_code_barre = ft.TextField(
            label="Code-barres", value=produit.code_barre if produit else "", expand=True
        )

        def generer_code(_):
            champ_code_barre.value = barcode_service.generer_code_barre()
            page.update()

        categorie_par_defaut = str(produit.categorie_id) if produit else str(categories[0].id)
        champ_categorie = ft.Dropdown(
            label="Catégorie",
            options=[ft.dropdown.Option(key=str(c.id), text=c.nom) for c in categories],
            value=categorie_par_defaut,
        )
        champ_fournisseur = ft.Dropdown(
            label="Fournisseur (optionnel)",
            options=[ft.dropdown.Option(key="", text="Aucun")] + [
                ft.dropdown.Option(key=str(f.id), text=f.nom) for f in fournisseurs
            ],
            value=str(produit.fournisseur_id) if produit and produit.fournisseur_id else "",
        )
        champ_unite = ft.RadioGroup(
            value=(produit.unite_vente.value if produit else TypeUnite.UNITE.value),
            content=ft.Row(
                [
                    ft.Radio(value=TypeUnite.UNITE.value, label="À l'unité"),
                    ft.Radio(value=TypeUnite.POIDS_VOLUME.value, label="Au poids / volume"),
                ]
            ),
        )
        champ_prix_achat = ft.TextField(label="Prix d'achat", value=str(produit.prix_achat) if produit else "0")
        champ_prix_vente = ft.TextField(label="Prix de vente", value=str(produit.prix_vente) if produit else "0")
        champ_stock = ft.TextField(
            label="Quantité en stock",
            value=str(produit.quantite_stock) if produit else "0",
            disabled=produit is not None,
        )
        champ_seuil = ft.TextField(label="Seuil d'alerte", value=str(produit.seuil_alerte) if produit else "0")
        champ_peremption = ft.TextField(
            label="Date de péremption (JJ/MM/AAAA, optionnel)",
            value=produit.date_peremption.strftime("%d/%m/%Y") if produit and produit.date_peremption else "",
            disabled=a_niveaux,
            hint_text="Désactivé : produit à niveaux de conditionnement" if a_niveaux else None,
        )
        champ_stock_negatif = ft.Checkbox(
            label="Autoriser la vente même si le stock affiché est insuffisant",
            value=produit.stock_negatif_autorise if produit else False,
        )
        erreur = ft.Text("", color=theme.DANGER, size=12, visible=False)

        def afficher_erreur(message: str) -> None:
            erreur.value = message
            erreur.visible = True
            page.update()

        def enregistrer(_):
            if not champ_nom.value or not champ_nom.value.strip():
                afficher_erreur("Le nom est obligatoire.")
                return
            if not champ_code_barre.value or not champ_code_barre.value.strip():
                afficher_erreur("Le code-barres est obligatoire (ou générez-en un).")
                return
            prix_achat = parse_nombre(champ_prix_achat.value or "")
            prix_vente = parse_nombre(champ_prix_vente.value or "")
            stock = parse_nombre(champ_stock.value or "")
            seuil = parse_nombre(champ_seuil.value or "")
            if None in (prix_achat, prix_vente, stock, seuil):
                afficher_erreur("Vérifiez les valeurs numériques saisies.")
                return
            date_peremption = None
            if champ_peremption.value and champ_peremption.value.strip():
                try:
                    date_peremption = datetime.strptime(champ_peremption.value.strip(), "%d/%m/%Y").date()
                except ValueError:
                    afficher_erreur("Date de péremption invalide (format JJ/MM/AAAA).")
                    return

            existant = stock_service.get_produit_by_code_barre(champ_code_barre.value.strip())
            if existant and (produit is None or existant.id != produit.id):
                afficher_erreur("Ce code-barres est déjà utilisé par un autre produit.")
                return

            try:
                if produit is None:
                    nouveau = Produit(
                        id=None,
                        nom=champ_nom.value.strip(),
                        code_barre=champ_code_barre.value.strip(),
                        code_barre_genere=False,
                        unite_vente=TypeUnite(champ_unite.value),
                        prix_achat=prix_achat,
                        prix_vente=prix_vente,
                        quantite_stock=stock,
                        seuil_alerte=seuil,
                        categorie_id=int(champ_categorie.value),
                        fournisseur_id=int(champ_fournisseur.value) if champ_fournisseur.value else None,
                        date_peremption=date_peremption,
                        stock_negatif_autorise=champ_stock_negatif.value,
                    )
                    stock_service.creer_produit(nouveau)
                else:
                    produit.nom = champ_nom.value.strip()
                    produit.code_barre = champ_code_barre.value.strip()
                    produit.unite_vente = TypeUnite(champ_unite.value)
                    produit.prix_achat = prix_achat
                    produit.prix_vente = prix_vente
                    produit.seuil_alerte = seuil
                    produit.categorie_id = int(champ_categorie.value)
                    produit.fournisseur_id = int(champ_fournisseur.value) if champ_fournisseur.value else None
                    produit.date_peremption = date_peremption
                    produit.stock_negatif_autorise = champ_stock_negatif.value
                    stock_service.modifier_produit(produit)
            except ValueError as exc:
                afficher_erreur(str(exc))
                return

            page.close(dialog)
            rafraichir()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Modifier le produit" if produit else "Nouveau produit"),
            content=ft.Column(
                [
                    champ_nom,
                    ft.Row([champ_code_barre, ft.IconButton(ft.Icons.QR_CODE, tooltip="Générer", on_click=generer_code)]),
                    champ_categorie,
                    champ_fournisseur,
                    champ_unite,
                    ft.Row([champ_prix_achat, champ_prix_vente]),
                    ft.Row([champ_stock, champ_seuil]),
                    champ_peremption,
                    champ_stock_negatif,
                    erreur,
                ],
                tight=True, spacing=10, width=420, scroll=ft.ScrollMode.AUTO, height=460,
            ),
            actions=[
                ft.TextButton("Annuler", on_click=lambda _: page.close(dialog)),
                ft.FilledButton("Enregistrer", on_click=enregistrer),
            ],
        )
        page.open(dialog)

    # ------------------------------------------------------------------
    # Gestion des niveaux de conditionnement
    # ------------------------------------------------------------------

    def ouvrir_niveaux(_, produit: Produit) -> None:
        corps_niveaux = ft.Column(spacing=8)

        def action_quantite(titre: str, on_confirm) -> None:
            champ_qte = ft.TextField(label="Quantité", autofocus=True)
            erreur_qte = ft.Text("", color=theme.DANGER, size=12, visible=False)

            def confirmer(_):
                quantite = parse_nombre(champ_qte.value or "")
                if quantite is None or quantite <= 0:
                    erreur_qte.value = "Quantité invalide."
                    erreur_qte.visible = True
                    page.update()
                    return
                try:
                    on_confirm(quantite)
                except ValueError as exc:
                    erreur_qte.value = str(exc)
                    erreur_qte.visible = True
                    page.update()
                    return
                page.close(sous_dialog)
                rafraichir_niveaux()

            sous_dialog = ft.AlertDialog(
                modal=True,
                title=ft.Text(titre),
                content=ft.Column([champ_qte, erreur_qte], tight=True, spacing=8, width=300),
                actions=[
                    ft.TextButton("Annuler", on_click=lambda _: page.close(sous_dialog)),
                    ft.FilledButton("Confirmer", on_click=confirmer),
                ],
            )
            page.open(sous_dialog)

        def ajouter_niveau(_):
            niveaux_existants = stock_service.list_niveaux(produit.id)
            champ_nom_n = ft.TextField(label="Nom du niveau (ex. Carton, Paquet, Unité)")
            champ_facteur = ft.TextField(label="Facteur de conversion (unités du niveau supérieur)")
            champ_pa = ft.TextField(label="Prix d'achat", value="0")
            champ_pv = ft.TextField(label="Prix de vente", value="0")
            champ_seuil_n = ft.TextField(label="Seuil d'alerte", value="0")
            erreur_n = ft.Text("", color=theme.DANGER, size=12, visible=False)

            def enregistrer_niveau(_):
                facteur = parse_entier(champ_facteur.value or "")
                pa, pv, seuil_n = (
                    parse_nombre(champ_pa.value or ""), parse_nombre(champ_pv.value or ""), parse_nombre(champ_seuil_n.value or "")
                )
                if not champ_nom_n.value or not champ_nom_n.value.strip():
                    erreur_n.value, erreur_n.visible = "Le nom est obligatoire.", True
                    page.update()
                    return
                if not facteur or facteur <= 0 or None in (pa, pv, seuil_n):
                    erreur_n.value, erreur_n.visible = "Vérifiez les valeurs saisies.", True
                    page.update()
                    return
                try:
                    stock_service.ajouter_niveau(produit.id, champ_nom_n.value.strip(), facteur, pa, pv, seuil_n)
                except ValueError as exc:
                    erreur_n.value, erreur_n.visible = str(exc), True
                    page.update()
                    return
                page.close(sous_dialog)
                rafraichir_niveaux()

            sous_dialog = ft.AlertDialog(
                modal=True,
                title=ft.Text(f"Nouveau niveau ({len(niveaux_existants) + 1}/4)"),
                content=ft.Column(
                    [champ_nom_n, champ_facteur, ft.Row([champ_pa, champ_pv]), champ_seuil_n, erreur_n],
                    tight=True, spacing=10, width=380,
                ),
                actions=[
                    ft.TextButton("Annuler", on_click=lambda _: page.close(sous_dialog)),
                    ft.FilledButton("Ajouter", on_click=enregistrer_niveau),
                ],
            )
            page.open(sous_dialog)

        def rafraichir_niveaux() -> None:
            niveaux = stock_service.list_niveaux(produit.id)
            if not niveaux:
                corps_niveaux.controls = [
                    ft.Text("Aucun niveau de conditionnement. Ce produit est vendu tel quel.",
                            size=12, color=theme.TEXT_SECONDARY)
                ]
            else:
                lignes = []
                for n in niveaux:
                    lignes.append(
                        ft.Container(
                            content=ft.Row(
                                [
                                    ft.Column(
                                        [
                                            ft.Text(f"{n.ordre}. {n.nom}", weight=ft.FontWeight.W_600, size=13),
                                            ft.Text(
                                                f"1 = {n.facteur_conversion} × niveau précédent · "
                                                f"stock {n.quantite_stock:g} · seuil {n.seuil_alerte:g}",
                                                size=11, color=theme.TEXT_SECONDARY,
                                            ),
                                        ],
                                        spacing=2, expand=True,
                                    ),
                                    alert_badge("Stock bas", "danger") if n.stock_bas else ft.Container(),
                                    ft.IconButton(
                                        ft.Icons.OPEN_IN_FULL, tooltip="Ouvrir",
                                        on_click=lambda _, niv=n: action_quantite(
                                            f"Ouvrir des « {niv.nom} »",
                                            lambda q, niv=niv: stock_service.ouvrir_niveau(niv.id, q, utilisateur_courant.id),
                                        ),
                                    ),
                                    ft.IconButton(
                                        ft.Icons.CALL_MERGE, tooltip="Recomposer",
                                        on_click=lambda _, niv=n: action_quantite(
                                            f"Recomposer des « {niv.nom} »",
                                            lambda q, niv=niv: stock_service.recomposer_niveau(niv.id, q, utilisateur_courant.id),
                                        ),
                                    ),
                                ],
                                spacing=6,
                            ),
                            padding=ft.padding.symmetric(vertical=6, horizontal=8),
                            border=ft.border.only(bottom=ft.BorderSide(1, theme.BORDER)),
                        )
                    )
                corps_niveaux.controls = lignes
            page.update()

        rafraichir_niveaux()
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Niveaux de conditionnement — {produit.nom}"),
            content=ft.Column([corps_niveaux], tight=True, width=420, height=320, scroll=ft.ScrollMode.AUTO),
            actions=[
                ft.TextButton("Ajouter un niveau", icon=ft.Icons.ADD, on_click=ajouter_niveau),
                ft.FilledButton("Fermer", on_click=lambda _: page.close(dialog)),
            ],
        )
        page.open(dialog)

    # ------------------------------------------------------------------
    # Suppression
    # ------------------------------------------------------------------

    def supprimer(produit: Produit) -> None:
        def confirmer(_):
            stock_service.supprimer_produit(produit.id)
            page.close(dialog)
            rafraichir()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Supprimer le produit ?"),
            content=ft.Text(f"« {produit.nom} » sera définitivement supprimé."),
            actions=[
                ft.TextButton("Annuler", on_click=lambda _: page.close(dialog)),
                ft.FilledButton("Supprimer", bgcolor=theme.DANGER, color="white", on_click=confirmer),
            ],
        )
        page.open(dialog)

    # ------------------------------------------------------------------
    # Liste principale
    # ------------------------------------------------------------------

    def rafraichir() -> None:
        produits = stock_service.rechercher_produits(champ_recherche.value or "")
        categories = {c.id: c for c in categorie_repo.list_all()}
        date_limite = date.today()

        if not produits:
            corps = empty_state("Aucun produit trouvé.", ft.Icons.INVENTORY_2_OUTLINED)
        else:
            lignes = []
            for p in produits:
                badges = []
                if p.stock_bas:
                    badges.append(alert_badge("Stock bas", "danger"))
                if p.date_peremption and p.date_peremption <= date_limite:
                    badges.append(alert_badge("Périmé", "danger"))
                elif p.date_peremption:
                    badges.append(alert_badge("Péremption proche", "warning"))
                categorie = categories.get(p.categorie_id)
                lignes.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(p.code_barre, size=12)),
                            ft.DataCell(ft.Text(p.nom)),
                            ft.DataCell(ft.Text(categorie.nom if categorie else "-")),
                            ft.DataCell(ft.Text(format_montant(p.prix_vente))),
                            ft.DataCell(ft.Text(f"{p.quantite_stock:g}")),
                            ft.DataCell(ft.Text(f"{p.seuil_alerte:g}")),
                            ft.DataCell(ft.Row(badges, spacing=4) if badges else ft.Text("-", color=theme.TEXT_SECONDARY)),
                            ft.DataCell(
                                ft.Row(
                                    [
                                        ft.IconButton(ft.Icons.LAYERS_OUTLINED, tooltip="Niveaux de conditionnement",
                                                      on_click=lambda e, pr=p: ouvrir_niveaux(e, pr)),
                                        ft.IconButton(ft.Icons.EDIT_OUTLINED, tooltip="Modifier",
                                                      on_click=lambda e, pr=p: ouvrir_formulaire_produit(e, pr)),
                                        ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip="Supprimer", icon_color=theme.DANGER,
                                                      on_click=lambda _, pr=p: supprimer(pr)),
                                    ],
                                    spacing=0,
                                )
                            ),
                        ]
                    )
                )
            corps = styled_data_table(
                ["Code-barres", "Nom", "Catégorie", "Prix vente", "Stock", "Seuil", "Alertes", "Actions"], lignes
            )

        contenu.controls = [
            ft.Row(
                [
                    theme.page_title("Produits"),
                    ft.Row(
                        [champ_recherche, ft.FilledButton("Nouveau produit", icon=ft.Icons.ADD, on_click=ouvrir_formulaire_produit)]
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            corps,
        ]
        page.update()

    rafraichir()
    return ft.Container(content=contenu, padding=24, expand=True)
