# Gestion Boutique

Logiciel de gestion pour boutique d'alimentation (stock, facturation, crédit) — application de bureau développée avec [Flet](https://flet.dev).

## Démarrage (développement)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

À la première exécution, l'application demande de créer le compte Gérant principal (aucun utilisateur n'existe encore).

## Génération de l'exécutable (.exe)

```bash
flet pack main.py --name GestionBoutique --icon assets/icons/app.ico
```

L'exécutable est généré dans `dist/`.

## État d'avancement

- [x] Module Gestion de Stock (produits, catégories, fournisseurs, niveaux de conditionnement, mouvements, alertes)
- [ ] Module Facturation
- [ ] Module Crédit
- [ ] Rapport de clôture journalière
