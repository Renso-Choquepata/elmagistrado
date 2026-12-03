"""Configuracion central del proyecto ElMagistrado."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Rutas de los modulos de archivos, plantillas e interfaz web
TEXTOS_DIR = BASE_DIR / "modulo_2_lectura_txt" / "textos"
PLANTILLAS_DIR = BASE_DIR / "modulo_3_plantilla_docx" / "templates"
SALIDA_DIR = BASE_DIR / "modulo_3_plantilla_docx" / "salida"
WEB_DIR = BASE_DIR / "interfaz_web"

# Configuracion de conexion a PostgreSQL local
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "elmagistrado")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
