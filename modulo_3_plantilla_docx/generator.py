"""Modulo 3: Renderizado de plantillas .docx por area usando docxtpl y Jinja2."""

from pathlib import Path
from tempfile import TemporaryDirectory

from docxtpl import DocxTemplate

from config import PLANTILLAS_DIR, SALIDA_DIR


class ErrorGeneracionDocumento(Exception):
    """Error producido al cargar o renderizar la plantilla Word."""


def resolver_ruta_plantilla(
    nombre_plantilla: str,
    plantillas_dir: Path = PLANTILLAS_DIR,
) -> Path:
    """Resuelve de forma segura la ruta de la plantilla .docx asignada al area."""
    base = plantillas_dir.resolve()
    ruta = (base / nombre_plantilla).resolve()
    if base not in ruta.parents or not ruta.is_file():
        raise ErrorGeneracionDocumento(
            f"No se encontro la plantilla '{nombre_plantilla}' en {base}."
        )
    return ruta


def renderizar_plantilla(
    encabezado: dict,
    cuerpo_parrafos: list[str],
    conclusiones: list[str],
    recomendaciones: list[str],
    plantillas_dir: Path = PLANTILLAS_DIR,
) -> DocxTemplate:
    """Compone el documento en memoria para la vista previa y la descarga."""
    nombre_plantilla = encabezado.get("plantilla", "")
    ruta_plantilla = resolver_ruta_plantilla(nombre_plantilla, plantillas_dir)

    contexto = {
        **encabezado,
        "cuerpo_parrafos": cuerpo_parrafos,
        "conclusiones": conclusiones,
        "recomendaciones": recomendaciones,
    }

    try:
        doc = DocxTemplate(str(ruta_plantilla))
        doc.render(contexto, autoescape=True)
        return doc
    except Exception as exc:
        raise ErrorGeneracionDocumento(
            f"Error al renderizar el documento '{encabezado['codigo']}.docx': {exc}"
        ) from exc


def generar_documento_docx(
    encabezado: dict,
    cuerpo_parrafos: list[str],
    conclusiones: list[str],
    recomendaciones: list[str],
    plantillas_dir: Path = PLANTILLAS_DIR,
    salida_dir: Path = SALIDA_DIR,
) -> Path:
    """
    Selecciona automaticamente la plantilla del area, inyecta el encabezado (PostgreSQL),
    el cuerpo (.txt) y las Conclusiones y Recomendaciones redactadas por Qwen3-1.7B,
    guardando y retornando la ruta del documento .docx generado.
    """
    doc = renderizar_plantilla(
        encabezado, cuerpo_parrafos, conclusiones, recomendaciones, plantillas_dir
    )
    ruta_salida = salida_dir / f"{encabezado['codigo']}.docx"

    try:
        # El visor puede seguir leyendo la versión anterior hasta completar el Word.
        salida_dir.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=salida_dir) as temporal:
            archivo = Path(temporal) / ruta_salida.name
            doc.save(str(archivo))
            archivo.replace(ruta_salida)
    except Exception as exc:
        raise ErrorGeneracionDocumento(
            f"Error al guardar el documento '{encabezado['codigo']}.docx': {exc}"
        ) from exc

    return ruta_salida
