"""Modulo 4: Rutas FastAPI que integran Base de Datos, Lectura TXT y Plantilla DOCX."""

import psycopg
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from modulo_1_base_datos.connection import verificar_conexion
from modulo_1_base_datos.queries import listar_informes, obtener_encabezado_por_codigo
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
)
from modulo_4_api.schemas import EstadoSalud, InformeEncabezado, InformeResumen

router = APIRouter(prefix="/api", tags=["Informes"])

DOCX_MEDIA_TYPE = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


@router.get("/salud", response_model=EstadoSalud)
def consultar_salud():
    """Verifica que el servidor FastAPI y PostgreSQL esten activos."""
    bd_ok = verificar_conexion()
    return EstadoSalud(
        estado="activo",
        postgresql="conectado" if bd_ok else "sin conexion",
    )


@router.get("/informes", response_model=list[InformeResumen])
def obtener_lista_informes():
    """Lista todos los informes registrados en PostgreSQL."""
    try:
        return listar_informes()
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


@router.get("/informes/{codigo}/generar")
def generar_informe_word(codigo: str):
    """
    Orquesta los 4 modulos y devuelve el documento Word (.docx) descargable:
    1. Valida el codigo y consulta el encabezado en PostgreSQL (Modulo 1).
    2. Lee y valida el cuerpo desde <codigo>.txt (Modulo 2).
    3. Renderiza la plantilla docxtpl/Jinja2 (Modulo 3).
    4. Entrega el archivo .docx como respuesta HTTP (Modulo 4).
    """
    try:
        codigo_valido = validar_codigo(codigo)
    except CodigoInformeInvalidoError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    # Paso 1: Modulo 1 - Consultar encabezado en PostgreSQL
    try:
        encabezado = obtener_encabezado_por_codigo(codigo_valido)
    except psycopg.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Error al consultar PostgreSQL: {exc}",
        ) from exc

    if encabezado is None:
        raise HTTPException(
            status_code=404,
            detail=f"El informe '{codigo_valido}' no esta registrado en la base de datos.",
        )

    # Paso 2: Modulo 2 - Leer archivo .txt y controlar errores
    try:
        cuerpo_parrafos = leer_cuerpo_txt(codigo_valido)
    except ArchivoNoEncontradoError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ArchivoVacioError, CodificacionInvalidaError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    # Paso 3: Modulo 3 - Generar documento Word con docxtpl
    try:
        ruta_docx = generar_documento_docx(encabezado, cuerpo_parrafos)
    except ErrorGeneracionDocumento as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    # Paso 4: Modulo 4 - Entregar el archivo .docx para descarga
    return FileResponse(
        path=str(ruta_docx),
        media_type=DOCX_MEDIA_TYPE,
        filename=f"{codigo_valido}.docx",
    )
