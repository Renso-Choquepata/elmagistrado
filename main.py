"""Punto de entrada de la aplicacion FastAPI - ElMagistrado (Entregable 1)."""

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config import WEB_DIR
from modulo_4_api.routes import router as informes_router

app = FastAPI(
    title="ElMagistrado - Generador Automatico de Informes Juridicos",
    description=(
        "Entregable 1: Integracion de PostgreSQL local, lectura de archivos .txt "
        "con manejo de errores, 5 plantillas Word (docxtpl/Jinja2) y API REST en FastAPI."
    ),
    version="1.0.0",
)

app.include_router(informes_router)
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


@app.get("/", include_in_schema=False)
def pagina_inicio():
    """Sirve la interfaz web principal de ElMagistrado."""
    return FileResponse(str(WEB_DIR / "index.html"))
