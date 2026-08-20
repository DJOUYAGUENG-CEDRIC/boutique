PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS utilisateur (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    identifiant TEXT NOT NULL UNIQUE,
    mot_de_passe TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('GERANT', 'CAISSIER'))
);

CREATE TABLE IF NOT EXISTS categorie (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    categorie_parent_id INTEGER REFERENCES categorie(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS fournisseur (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    telephone TEXT,
    adresse TEXT
);

CREATE TABLE IF NOT EXISTS produit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    code_barre TEXT NOT NULL UNIQUE,
    code_barre_genere INTEGER NOT NULL DEFAULT 0 CHECK (code_barre_genere IN (0, 1)),
    unite_vente TEXT NOT NULL CHECK (unite_vente IN ('UNITE', 'POIDS_VOLUME')),
    prix_achat REAL NOT NULL DEFAULT 0,
    prix_vente REAL NOT NULL DEFAULT 0,
    quantite_stock REAL NOT NULL DEFAULT 0,
    seuil_alerte REAL NOT NULL DEFAULT 0,
    date_peremption TEXT,
    stock_negatif_autorise INTEGER NOT NULL DEFAULT 0 CHECK (stock_negatif_autorise IN (0, 1)),
    categorie_id INTEGER NOT NULL REFERENCES categorie(id),
    fournisseur_id INTEGER REFERENCES fournisseur(id)
);

CREATE TABLE IF NOT EXISTS niveau_conditionnement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER NOT NULL REFERENCES produit(id) ON DELETE CASCADE,
    ordre INTEGER NOT NULL,
    nom TEXT NOT NULL,
    facteur_conversion INTEGER NOT NULL CHECK (facteur_conversion > 0),
    prix_achat REAL NOT NULL DEFAULT 0,
    prix_vente REAL NOT NULL DEFAULT 0,
    quantite_stock REAL NOT NULL DEFAULT 0,
    seuil_alerte REAL NOT NULL DEFAULT 0,
    UNIQUE (produit_id, ordre)
);

CREATE TABLE IF NOT EXISTS mouvement_stock (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL CHECK (type IN ('ENTREE', 'SORTIE', 'OUVERTURE', 'RECOMPOSITION', 'AJUSTEMENT', 'PERTE')),
    quantite REAL NOT NULL,
    date TEXT NOT NULL,
    motif TEXT,
    produit_id INTEGER NOT NULL REFERENCES produit(id),
    niveau_conditionnement_id INTEGER REFERENCES niveau_conditionnement(id),
    utilisateur_id INTEGER NOT NULL REFERENCES utilisateur(id)
);

CREATE INDEX IF NOT EXISTS idx_produit_categorie ON produit(categorie_id);
CREATE INDEX IF NOT EXISTS idx_produit_fournisseur ON produit(fournisseur_id);
CREATE INDEX IF NOT EXISTS idx_niveau_produit ON niveau_conditionnement(produit_id);
CREATE INDEX IF NOT EXISTS idx_mouvement_produit ON mouvement_stock(produit_id);
CREATE INDEX IF NOT EXISTS idx_mouvement_date ON mouvement_stock(date);
