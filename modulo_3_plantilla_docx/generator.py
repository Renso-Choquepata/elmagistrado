"""Modulo 3: Renderizado de plantillas .docx por area usando docxtpl y Jinja2."""

from pathlib import Path

from docxtpl import DocxTemplate

from config import PLANTILLAS_DIR, SALIDA_DIR


class ErrorGeneracionDocumento(Exception):
    """Error producido al cargar o renderizar la plantilla Word."""


def obtener_secciones_base(encabezado: dict) -> dict[str, list[str]]:
    """
    Proporciona textos de prueba para Conclusiones y Recomendaciones en el Entregable 1,
    manteniendo los marcadores Jinja2 listos y verificables en las 5 plantillas.
    """
    return {
        "conclusiones": [
            (
                f"El expediente {encabezado['expediente']} correspondiente al area "
                f"{encabezado['area']} ({encabezado['sede']}) cuenta con los datos "
                f"de encabezado y antecedentes debidamente registrados."
            ),
            (
                f"La documentacion revisada respalda el tramite solicitado por "
                f"{encabezado['solicitante']} conforme a la normativa peruana vigente."
            ),
        ],
        "recomendaciones": [
            (
                f"Continuar con el tramite regular ante {encabezado['entidad']}, "
                f"verificando los anexos originales antes de su presentacion."
            ),
            (
                "Notificar al solicitante el avance del expediente a traves de su "
                "domicilio procesal o casilla electronica SINOE registrada."
            ),
        ],
    }


def resolver_ruta_plantilla(nombre_plantilla: str, plantillas_dir: Path = PLANTILLAS_DIR) -> Path:
    """Resuelve de forma segura la ruta de la plantilla .docx asignada al area."""
    base = plantillas_dir.resolve()
    ruta = (base / nombre_plantilla).resolve()
    if base not in ruta.parents or not ruta.is_file():
        raise ErrorGeneracionDocumento(
            f"No se encontro la plantilla '{nombre_plantilla}' en {base}."
        )
    return ruta


def generar_documento_docx(
    encabezado: dict,
    cuerpo_parrafos: list[str],
    plantillas_dir: Path = PLANTILLAS_DIR,
    salida_dir: Path = SALIDA_DIR,
) -> Path:
    """
    Selecciona automaticamente la plantilla del area (Notarial, Civil, Familia,
    Penal y Fiscal o Administrativo y Laboral), inyecta el contexto Jinja2
    y guarda el documento .docx resultante.
    """
    nombre_plantilla = encabezado.get("plantilla", "")
    ruta_plantilla = resolver_ruta_plantilla(nombre_plantilla, plantillas_dir)

    secciones = obtener_secciones_base(encabezado)
    contexto = {
        **encabezado,
        "cuerpo_parrafos": cuerpo_parrafos,
        "conclusiones": secciones["conclusiones"],
        "recomendaciones": secciones["recomendaciones"],
    }

    salida_dir.mkdir(parents=True, exist_ok=True)
    ruta_salida = salida_dir / f"{encabezado['codigo']}.docx"

    try:
        doc = DocxTemplate(str(ruta_plantilla))
        doc.render(contexto)
        doc.save(str(ruta_salida))
    except Exception as exc:
        raise ErrorGeneracionDocumento(
            f"Error al renderizar el documento '{encabezado['codigo']}.docx': {exc}"
        ) from exc

    return ruta_salida
