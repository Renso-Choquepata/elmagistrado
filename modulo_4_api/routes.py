"""Modulo 4: Rutas FastAPI que integran PostgreSQL, Lectura TXT, Qwen3-1.7B y Plantilla DOCX."""

import csv
from datetime import date, datetime
import io
import time
import unicodedata
from pathlib import Path
from zipfile import BadZipFile

import psycopg
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response

from config import APP_LOGIN_PASSWORD, APP_LOGIN_USER, OLLAMA_MODEL, SALIDA_DIR
from modulo_1_base_datos.connection import verificar_conexion
from modulo_1_base_datos.queries import (
    CodigoDuplicadoError,
    ErrorDatosInforme,
    buscar_responsable_por_correo,
    crear_informe,
    listar_informes,
    listar_plantillas,
    listar_responsables,
    listar_sedes,
    obtener_encabezado_por_codigo,
    obtener_siguiente_codigo,
)
from modulo_2_lectura_txt.exceptions import (
    ArchivoNoEncontradoError,
    ArchivoVacioError,
    CodificacionInvalidaError,
    CodigoInformeInvalidoError,
)
from modulo_2_lectura_txt.reader import guardar_cuerpo_txt, leer_cuerpo_txt, validar_codigo
from modulo_3_plantilla_docx.generator import (
    ErrorGeneracionDocumento,
    generar_documento_docx,
    renderizar_plantilla,
)
from modulo_4_api.schemas import (
    CatalogosResponse,
    ErrorFilaCSV,
    EstadoSalud,
    ImportarCSVRequest,
    InformeEncabezado,
    InformeResumen,
    LoginRequest,
    LoginResponse,
    NuevoInformeRequest,
    Plantilla,
    ResultadoGeneracionIA,
    ResultadoImportacionCSV,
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

CSV_COLUMNAS_CANONICAS = [
    "codigo",
    "area",
    "titulo",
    "expediente",
    "fecha_emision",
    "sede",
    "objeto",
    "solicitante",
    "solicitante_dni",
    "solicitante_domicilio",
    "domicilio_procesal",
    "casilla_sinoe",
    "responsable",
    "antecedentes",
]

CSV_ALIAS_COLUMNAS = {
    "codigo": "codigo",
    "area": "area",
    "especialidad": "area",
    "plantilla": "plantilla",
    "formato": "plantilla",
    "titulo": "titulo",
    "expediente": "expediente",
    "kardex": "expediente",
    "registro_kardex": "expediente",
    "carpeta_fiscal": "expediente",
    "fecha_emision": "fecha_emision",
    "fecha": "fecha_emision",
    "sede": "sede",
    "objeto": "objeto",
    "objeto_informe": "objeto",
    "solicitante": "solicitante",
    "nombre_solicitante": "solicitante",
    "nombres": "solicitante",
    "solicitante_dni": "solicitante_dni",
    "dni": "solicitante_dni",
    "solicitante_domicilio": "solicitante_domicilio",
    "domicilio": "solicitante_domicilio",
    "domicilio_real": "solicitante_domicilio",
    "domicilio_procesal": "domicilio_procesal",
    "casilla_sinoe": "casilla_sinoe",
    "sinoe": "casilla_sinoe",
    "responsable": "responsable",
    "abogado": "responsable",
    "registro_icap": "responsable",
    "antecedentes": "antecedentes",
    "cuerpo": "antecedentes",
    "hechos": "antecedentes",
    "texto": "antecedentes",
}


def _normalizar_cabecera(nombre: str) -> str:
    limpio = unicodedata.normalize("NFD", (nombre or "").lstrip("\ufeff").strip())
    sin_tildes = "".join(c for c in limpio if unicodedata.category(c) != "Mn")
    return sin_tildes.lower().replace(" ", "_").replace("-", "_")


def _parsear_fecha(valor: str) -> date:
    texto = (valor or "").strip()
    if not texto:
        return date.today()
    for formato in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    raise ErrorDatosInforme(
        f"Fecha de emision invalida '{texto}'. Use YYYY-MM-DD o DD/MM/YYYY."
    )


def _normalizar_antecedentes(texto: str) -> str:
    limpio = (texto or "").replace("\\n", "\n").strip()
    if "\n" not in limpio and "|" in limpio:
        limpio = "\n\n".join(parte.strip() for parte in limpio.split("|") if parte.strip())
    return limpio


def _registrar_caso(datos: dict) -> dict:
    codigo_raw = (datos.get("codigo") or "").strip()
    codigo_valido = validar_codigo(codigo_raw) if codigo_raw else ""

    area = (datos.get("area") or "").strip()
    plantilla = (datos.get("plantilla") or "").strip()
    if not area and not plantilla:
        raise ErrorDatosInforme("Debe seleccionar una especialidad o plantilla.")

    obligatorios = {
        "titulo": "titulo del informe",
        "objeto": "objeto del informe",
        "solicitante": "nombre del solicitante",
        "solicitante_dni": "DNI del solicitante",
        "solicitante_domicilio": "domicilio real del solicitante",
    }
    for campo, etiqueta in obligatorios.items():
        if not (datos.get(campo) or "").strip():
            raise ErrorDatosInforme(f"Falta completar el campo obligatorio: {etiqueta}.")

    antecedentes = _normalizar_antecedentes(datos.get("antecedentes") or "")
    if not antecedentes:
        raise ArchivoVacioError("Debe ingresar los antecedentes del caso para generar el documento.")

    fecha = _parsear_fecha(datos.get("fecha_emision") or "")

    payload = {
        "codigo": codigo_valido,
        "area": area,
        "plantilla": plantilla,
        "titulo": datos["titulo"],
        "fecha_emision": fecha,
        "expediente": datos.get("expediente") or "",
        "objeto": datos["objeto"],
        "sede": datos.get("sede") or "Puno",
        "solicitante": datos["solicitante"],
        "solicitante_dni": datos["solicitante_dni"],
        "solicitante_domicilio": datos["solicitante_domicilio"],
        "domicilio_procesal": datos.get("domicilio_procesal") or "",
        "casilla_sinoe": datos.get("casilla_sinoe") or "",
        "responsable": datos.get("responsable") or "",
    }
    return crear_informe(
        payload,
        guardar_txt_cb=lambda cod: guardar_cuerpo_txt(cod, antecedentes),
    )


@router.post("/auth/login", response_model=LoginResponse)
def iniciar_sesion(credenciales: LoginRequest):
    """Autenticacion basica para el ingreso al despacho juridico."""
    usuario = credenciales.usuario.strip()
    password = credenciales.password
    if not usuario or not password:
        raise HTTPException(status_code=400, detail="Ingresa tu usuario y contraseña.")

    if usuario.lower() in {APP_LOGIN_USER.lower(), "abogado@elmagistrado.pe"} and password == APP_LOGIN_PASSWORD:
        return LoginResponse(
            autenticado=True,
            usuario=usuario,
            nombre="Dirección del Despacho",
            cargo="Administrador del Estudio Jurídico",
        )

    try:
        abogado = buscar_responsable_por_correo(usuario)
    except psycopg.Error:
        abogado = None

    if abogado and password == APP_LOGIN_PASSWORD:
        return LoginResponse(
            autenticado=True,
            usuario=abogado["correo"],
            nombre=abogado["nombres"],
            cargo=abogado["cargo"],
        )

    raise HTTPException(
        status_code=401,
        detail="Credenciales incorrectas. Verifica tu usuario y contraseña.",
    )


@router.get("/catalogos", response_model=CatalogosResponse)
def obtener_catalogos():
    """Devuelve plantillas, sedes, abogados responsables y codigo sugerido para nuevos casos."""
    try:
        return CatalogosResponse(
            plantillas=listar_plantillas(),
            sedes=listar_sedes(),
            responsables=listar_responsables(),
            siguiente_codigo=obtener_siguiente_codigo(),
        )
    except psycopg.Error as exc:
        raise HTTPException(503, "No se pudieron consultar los catálogos del despacho.") from exc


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


@router.post("/informes", response_model=InformeEncabezado, status_code=201)
def crear_nuevo_informe(solicitud: NuevoInformeRequest):
    """Registra un nuevo caso en PostgreSQL y guarda sus antecedentes en .txt."""
    try:
        return _registrar_caso(solicitud.model_dump())
    except CodigoDuplicadoError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except CodigoInformeInvalidoError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except (ErrorDatosInforme, ArchivoVacioError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except psycopg.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"No se pudo guardar el caso en PostgreSQL: {exc}",
        ) from exc


@router.get("/informes/plantilla-csv")
def descargar_plantilla_csv():
    """Descarga un archivo CSV de ejemplo listo para importar nuevos casos."""
    salida = io.StringIO()
    escritor = csv.writer(salida)
    escritor.writerow(CSV_COLUMNAS_CANONICAS)
    escritor.writerow([
        "",
        "Notarial",
        "Informe Juridico sobre Compraventa de Inmueble Urbano",
        "NOT-2026-00315",
        date.today().isoformat(),
        "Puno",
        "Formalizacion de minuta de compraventa de predio urbano inscrito en SUNARP Puno",
        "Rosa Elena Quispe Mamani",
        "45218934",
        "Jr. Deza N.° 412, Cercado, Puno",
        "Jr. Puno N.° 518, Puno",
        "18420",
        "Abog. Maribel Quispe Condori",
        "PRIMERO.- La solicitante acredita ser propietaria registral del inmueble ubicado en el cercado de Puno conforme a la Partida Electronica N.° 11048210. | SEGUNDO.- Se solicita la revision de minuta de compraventa y verificacion de cargas registrales vigentes conforme al D.L. N.° 1049 y al Codigo Civil.",
    ])
    escritor.writerow([
        "",
        "Civil",
        "Informe Procesal sobre Cumplimiento de Contrato de Obra",
        "00725-2026-0-2111-JR-CI-02",
        date.today().isoformat(),
        "Juliaca",
        "Exigencia judicial de cumplimiento contractual e indemnizacion por mora",
        "Marco Antonio Flores Condori",
        "46821045",
        "Jr. Mariano Nunez N.° 630, Juliaca",
        "Jr. 9 de Octubre N.° 412, Juliaca",
        "58910",
        "Abog. Roberto Mamani Apaza",
        "PRIMERO.- Con fecha 15 de enero de 2026 se suscribio contrato privado de ejecucion de obra civil en la ciudad de Juliaca con plazo de entrega vencido. | SEGUNDO.- Pese a las cartas notariales cursadas, persiste el incumplimiento contractual acreditado mediante acta de constatacion.",
    ])
    return Response(
        content="\ufeff" + salida.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="plantilla_casos_elmagistrado.csv"'
        },
    )


@router.post("/informes/importar-csv", response_model=ResultadoImportacionCSV)
def importar_informes_csv(solicitud: ImportarCSVRequest):
    """Importa uno o varios casos desde contenido CSV a PostgreSQL y crea sus archivos .txt."""
    contenido = (solicitud.contenido_csv or "").lstrip("\ufeff").strip()
    if not contenido:
        raise HTTPException(status_code=422, detail="El archivo CSV está vacío.")

    primera_linea = contenido.splitlines()[0]
    delimitador = ";" if primera_linea.count(";") > primera_linea.count(",") else ","
    lector = csv.DictReader(io.StringIO(contenido), delimiter=delimitador)
    if not lector.fieldnames:
        raise HTTPException(status_code=422, detail="El archivo CSV no tiene encabezados válidos.")

    mapa_columnas = {}
    for col in lector.fieldnames:
        clave = CSV_ALIAS_COLUMNAS.get(_normalizar_cabecera(col))
        if clave:
            mapa_columnas[col] = clave

    if "titulo" not in mapa_columnas.values() or "antecedentes" not in mapa_columnas.values():
        raise HTTPException(
            status_code=422,
            detail=(
                "El CSV debe incluir al menos las columnas: area (o plantilla), titulo, objeto, "
                "solicitante, solicitante_dni, solicitante_domicilio y antecedentes."
            ),
        )

    codigos_creados: list[str] = []
    errores: list[ErrorFilaCSV] = []
    total_filas = 0

    for numero_fila, fila_cruda in enumerate(lector, start=2):
        if not any((v or "").strip() for v in fila_cruda.values()):
            continue
        total_filas += 1
        datos_fila = {}
        for col_original, clave_canonica in mapa_columnas.items():
            valor = (fila_cruda.get(col_original) or "").strip()
            if valor or clave_canonica not in datos_fila:
                datos_fila[clave_canonica] = valor

        try:
            creado = _registrar_caso(datos_fila)
            codigos_creados.append(creado["codigo"])
        except (
            CodigoDuplicadoError,
            CodigoInformeInvalidoError,
            ErrorDatosInforme,
            ArchivoVacioError,
        ) as exc:
            errores.append(
                ErrorFilaCSV(
                    fila=numero_fila,
                    codigo=datos_fila.get("codigo", ""),
                    motivo=str(exc),
                )
            )
        except psycopg.Error as exc:
            raise HTTPException(
                status_code=503,
                detail=f"Error de conexión con PostgreSQL durante la importación: {exc}",
            ) from exc

    if total_filas == 0:
        raise HTTPException(status_code=422, detail="El archivo CSV no contiene filas de datos.")

    return ResultadoImportacionCSV(
        total_filas=total_filas,
        creados=len(codigos_creados),
        codigos=codigos_creados,
        errores=errores,
    )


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
