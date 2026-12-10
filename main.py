"""Punto de entrada de la aplicacion FastAPI - ElMagistrado (Entregable 2)."""

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config import WEB_DIR
from modulo_4_api.routes import router as informes_router

app = FastAPI(
    title="ElMagistrado - Generador Automatico de Informes Juridicos con IA",
    description=(
        "Sistema completo: PostgreSQL local, lectura validada de archivos .txt, "
        "redaccion de Conclusiones y Recomendaciones con Qwen3-1.7B local, "
        "5 plantillas Word (docxtpl/Jinja2) y API REST en FastAPI."
    ),
    version="2.0.0",
)

app.include_router(informes_router)
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


@app.get("/", include_in_schema=False)
def pagina_inicio():
    """Sirve la interfaz web principal de ElMagistrado."""
    return FileResponse(str(WEB_DIR / "index.html"))
