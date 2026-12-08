import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

# Não inclua "database" aqui: o etl.py seleciona o banco em cada conexão.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
}

OLTP_DATABASE = "enade_analytics_oltp"
DW_DATABASE = "enade_analytics_dw"

LOG_FOLDER = BASE_DIR / "logs"
EXPORT_FOLDER = BASE_DIR.parent / "Etapa_4_DW" / "dw_export"