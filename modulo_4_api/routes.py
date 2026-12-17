"""Modulo 4: Rutas FastAPI que integran PostgreSQL, Lectura TXT, Qwen3-1.7B y Plantilla DOCX."""

import time
from pathlib import Path
from zipfile import BadZipFile

import psycopg
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from config import OLLAMA_MODEL, SALIDA_DIR
from modulo_1_base_datos.connection import verificar_conexion
from modulo_1_base_datos.queries import listar_informes, listar_plantillas, obtener_encabezado_por_codigo
from modulo_2_lectura_txt.exceptions import (
    ArchivoNoEncontradoError,
    ArchivoVacioError,
    CodificacionInvalidaError,
    CodigoInformeInvalidoError,
)
from modulo_2_lectura_txt.reader import leer_cuerpo_txt, validar_codigo
from modulo_3_plantilla_docx.generator import (
    ErrorGeneracionDocumento,
    generar_documento_docx,
    renderizar_plantilla,
)
from modulo_4_api.schemas import (
    EstadoSalud,
    InformeEncabezado,
    InformeResumen,
    ResultadoGeneracionIA,
    Plantilla,
    VistaDocumento,
)
from modulo_5_ia.llm_service import (
    ErrorModeloIA,
    generar_conclusiones_y_recomendaciones,
    verificar_ollama,
)

router = APIRouter(prefix="/api", tags=["Informes"])

DOCX_MEDIA_TYPE = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


@router.get("/plantillas", response_model=list[Plantilla])
def obtener_plantillas():
    try:
        return listar_plantillas()
    except psycopg.Error as exc:
        raise HTTPException(503, "No se pudo consultar el catálogo de plantillas.") from exc


def _preparar_encabezado(codigo: str, plantilla: str | None) -> dict:
    encabezado = obtener_detalle_informe(codigo)
    if plantilla is None or plantilla == encabezado["plantilla"]:
        return encabezado
    if not any(item["plantilla"] == plantilla for item in obtener_plantillas()):
        raise HTTPException(422, "El formato elegido no está en el catálogo.")
    return {**encabezado, "plantilla": plantilla}


def _leer_antecedentes(codigo_valido: str) -> list[str]:
    # Modulo 2: Leer y validar cuerpo desde <codigo>.txt
    try:
        return leer_cuerpo_txt(codigo_valido)
    except ArchivoNoEncontradoError as exc:
        raise HTTPException(status_code=404, detail="Falta el archivo de antecedentes del expediente.") from exc
    except (ArchivoVacioError, CodificacionInvalidaError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def _ejecutar_flujo_completo(
    codigo: str, plantilla: str | None = None,
) -> tuple[str, dict, list[str], dict, str, float]:
    encabezado = _preparar_encabezado(codigo, plantilla)
    codigo_valido = validar_codigo(codigo)
    cuerpo_parrafos = _leer_antecedentes(codigo_valido)

    # Modulo 5: Generar Conclusiones y Recomendaciones con Qwen3-1.7B local
    inicio = time.perf_counter()
    try:
        secciones_ia = generar_conclusiones_y_recomendaciones(encabezado, cuerpo_parrafos)
    except ErrorModeloIA as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    duracion = round(time.perf_counter() - inicio, 2)

    # Modulo 3: Renderizar plantilla Word del area
    try:
        ruta_docx = generar_documento_docx(
            encabezado=encabezado,
            cuerpo_parrafos=cuerpo_parrafos,
            conclusiones=secciones_ia["conclusiones"],
            recomendaciones=secciones_ia["recomendaciones"],
        )
    except ErrorGeneracionDocumento as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return codigo_valido, encabezado, cuerpo_parrafos, secciones_ia, str(ruta_docx), duracion


@router.get("/salud", response_model=EstadoSalud)
def consultar_salud():
    """Verifica el estado de FastAPI, PostgreSQL local y Ollama (Qwen3-1.7B)."""
    bd_ok = verificar_conexion()
    ia = verificar_ollama()
    if ia["activo"] and ia["modelo_disponible"]:
        estado_ia = "disponible"
    elif ia["activo"]:
        estado_ia = "modelo no encontrado"
    else:
        estado_ia = "sin conexion"

    return EstadoSalud(
        estado="activo",
        postgresql="conectado" if bd_ok else "sin conexion",
        ollama=estado_ia,
        modelo_ia=ia["modelo"],
    )


@router.get("/informes", response_model=list[InformeResumen])
def obtener_lista_informes():
    """Lista todos los informes registrados en PostgreSQL."""
    try:
        return [
            {**item, "generado": _ruta_guardada(item["codigo"]) is not None}
            for item in listar_informes()
        ]
    except psycopg.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Error de conexion con PostgreSQL: {exc}",
        ) from exc


@router.get("/informes/{codigo}", response_model=InformeEncabezado)
def obtener_detalle_informe(codigo: str):
    """Devuelve los datos del encabezado de un informe desde PostgreSQL."""
    try:
        codigo_valido = validar_codigo(codigo)
    except CodigoInformeInvalidoError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        encabezado = obtener_encabezado_por_codigo(codigo_valido)
    except psycopg.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Error de conexion con PostgreSQL: {exc}",
        ) from exc

    if encabezado is None:
        raise HTTPException(
            status_code=404,
            detail=f"No existe ningun informe con el codigo '{codigo_valido}' en PostgreSQL.",
        )
    return encabezado


@router.post("/informes/{codigo}/generar-ia", response_model=ResultadoGeneracionIA)
def generar_informe_con_vista_previa(codigo: str, plantilla: str | None = None):
    """
    Ejecuta el flujo completo con Qwen3-1.7B, guarda el .docx y devuelve la vista previa
    del cuerpo, Conclusiones y Recomendaciones junto con el enlace de descarga.
    """
    codigo_valido, encabezado, cuerpo, secciones_ia, _, duracion = _ejecutar_flujo_completo(codigo, plantilla)
    return ResultadoGeneracionIA(
        codigo=codigo_valido,
        titulo=encabezado["titulo"],
        area=encabezado["area"],
        plantilla=encabezado["plantilla"],
        modelo_ia=OLLAMA_MODEL,
        tiempo_segundos=duracion,
        cuerpo_parrafos=cuerpo,
        conclusiones=secciones_ia["conclusiones"],
        recomendaciones=secciones_ia["recomendaciones"],
        url_descarga=f"/api/informes/{codigo_valido}/descargar",
    )


def _ruta_guardada(codigo: str) -> Path | None:
    ruta = (SALIDA_DIR / f"{codigo}.docx").resolve()
    if ruta.parent == SALIDA_DIR.resolve() and ruta.is_file():
        return ruta
    return None


@router.get("/informes/{codigo}/antecedentes", response_model=list[str])
def consultar_antecedentes(codigo: str):
    return _leer_antecedentes(obtener_detalle_informe(codigo)["codigo"])


@router.get("/informes/{codigo}/vista", response_model=VistaDocumento)
def visualizar_documento(codigo: str, plantilla: str | None = None):
    """Lee el Word guardado o compone un borrador sin IA si se indica plantilla."""
    encabezado = _preparar_encabezado(codigo, plantilla)
    if plantilla is not None:
        cuerpo = _leer_antecedentes(encabezado["codigo"])
        try:
            doc = renderizar_plantilla(
                encabezado, cuerpo, ["Por generar"], ["Por generar"]
            ).docx
        except ErrorGeneracionDocumento as exc:
            raise HTTPException(500, "No se pudo preparar la plantilla.") from exc
    else:
        ruta = _ruta_guardada(encabezado["codigo"])
        if not ruta:
            raise HTTPException(404, "No hay un documento guardado para este expediente.")
        try:
            doc = Document(ruta)
        except (OSError, ValueError, BadZipFile, PackageNotFoundError, KeyError) as exc:
            raise HTTPException(422, "No se pudo leer el archivo Word.") from exc

    bloques = []
    for elemento in doc.iter_inner_content():
        if isinstance(elemento, Table):
            bloques.append([[celda.text for celda in fila.cells] for fila in elemento.rows])
        else:
            bloques.append(elemento.text)
    return VistaDocumento(bloques=bloques)


@router.get("/informes/{codigo}/descargar")
def descargar_informe_generado(codigo: str):
    """Descarga el archivo .docx previamente generado para el codigo indicado."""
    try:
        codigo_valido = validar_codigo(codigo)
    except CodigoInformeInvalidoError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    ruta_docx = _ruta_guardada(codigo_valido)
    if ruta_docx is None:
        raise HTTPException(
            status_code=404,
            detail=f"Aun no se ha generado el documento '{codigo_valido}.docx'.",
        )

    return FileResponse(
        path=str(ruta_docx),
        media_type=DOCX_MEDIA_TYPE,
        filename=f"{codigo_valido}.docx",
    )


@router.get("/informes/{codigo}/generar")
def generar_informe_word(codigo: str):
    """Genera el informe completo con Qwen3-1.7B y devuelve directamente el archivo .docx."""
    codigo_valido, _, _, _, ruta_docx, _ = _ejecutar_flujo_completo(codigo)
    return FileResponse(
        path=ruta_docx,
        media_type=DOCX_MEDIA_TYPE,
        filename=f"{codigo_valido}.docx",
    )
