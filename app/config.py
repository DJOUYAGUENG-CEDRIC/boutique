from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "boutique.db"
SCHEMA_PATH = BASE_DIR / "app" / "database" / "schema.sql"
BACKUP_DIR = DATA_DIR / "backups"

DEVISE = "FCFA"
MAX_NIVEAUX_CONDITIONNEMENT = 4
SEUIL_ALERTE_PEREMPTION_JOURS = 7
