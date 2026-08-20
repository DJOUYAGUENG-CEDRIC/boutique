from collections.abc import Callable

import flet as ft

from app.models.utilisateur import Utilisateur
from app.services.auth_service import AuthService
from app.ui import theme


def build_login_view(
    page: ft.Page, auth_service: AuthService, on_success: Callable[[Utilisateur], None]
) -> ft.Control:
    premiere_configuration = auth_service.aucun_utilisateur()
    erreur = ft.Text("", color=theme.DANGER, size=13, visible=False)

    def afficher_erreur(message: str) -> None:
        erreur.value = message
        erreur.visible = True
        page.update()

    if premiere_configuration:
        champ_nom = ft.TextField(label="Votre nom")
        champ_identifiant = ft.TextField(label="Identifiant")
        champ_mdp = ft.TextField(label="Mot de passe", password=True, can_reveal_password=True)
        champ_mdp_confirm = ft.TextField(label="Confirmer le mot de passe", password=True, can_reveal_password=True)

        def valider(_):
            if not champ_nom.value or not champ_identifiant.value or not champ_mdp.value:
                afficher_erreur("Tous les champs sont obligatoires.")
                return
            if champ_mdp.value != champ_mdp_confirm.value:
                afficher_erreur("Les mots de passe ne correspondent pas.")
                return
            utilisateur = auth_service.creer_premier_gerant(
                champ_nom.value.strip(), champ_identifiant.value.strip(), champ_mdp.value
            )
            on_success(utilisateur)

        formulaire = ft.Column(
            [
                ft.Text("Configuration initiale", size=20, weight=ft.FontWeight.BOLD),
                ft.Text(
                    "Créez le compte Gérant principal pour démarrer.",
                    size=13, color=theme.TEXT_SECONDARY,
                ),
                champ_nom, champ_identifiant, champ_mdp, champ_mdp_confirm,
                erreur,
                ft.FilledButton("Créer le compte", icon=ft.Icons.CHECK, on_click=valider, width=320),
            ],
            spacing=14,
            tight=True,
        )
    else:
        champ_identifiant = ft.TextField(label="Identifiant", autofocus=True)
        champ_mdp = ft.TextField(label="Mot de passe", password=True, can_reveal_password=True)

        def valider(_):
            utilisateur = auth_service.se_connecter(champ_identifiant.value or "", champ_mdp.value or "")
            if utilisateur is None:
                afficher_erreur("Identifiant ou mot de passe incorrect.")
                return
            on_success(utilisateur)

        champ_mdp.on_submit = valider

        formulaire = ft.Column(
            [
                ft.Text("Connexion", size=20, weight=ft.FontWeight.BOLD),
                champ_identifiant, champ_mdp,
                erreur,
                ft.FilledButton("Se connecter", icon=ft.Icons.LOGIN, on_click=valider, width=320),
            ],
            spacing=14,
            tight=True,
        )

    return ft.Container(
        content=ft.Row(
            [
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Icon(ft.Icons.STOREFRONT, size=48, color=theme.PRIMARY),
                            ft.Text("Gestion Boutique", size=22, weight=ft.FontWeight.BOLD),
                            ft.Container(height=10),
                            formulaire,
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        tight=True,
                    ),
                    bgcolor=theme.SURFACE,
                    border=ft.border.all(1, theme.BORDER),
                    border_radius=theme.RADIUS,
                    padding=40,
                    width=420,
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        alignment=ft.alignment.center,
        expand=True,
        bgcolor=theme.BACKGROUND,
    )
