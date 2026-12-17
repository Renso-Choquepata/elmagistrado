"""Modulo 1: Consultas SQL para extraer y registrar datos de informes."""

from datetime import date
import re
import unicodedata
from typing import Callable, Optional

from modulo_1_base_datos.connection import obtener_conexion


class ErrorDatosInforme(ValueError):
    """Error de validacion o referencia al registrar un informe en PostgreSQL."""


class CodigoDuplicadoError(ErrorDatosInforme):
    """Se lanza cuando ya existe un informe con el mismo codigo."""


def _normalizar_clave(texto: str) -> str:
    limpio = unicodedata.normalize("NFD", (texto or "").strip())
    sin_tildes = "".join(c for c in limpio if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", sin_tildes).lower()

SQL_ENCABEZADO_POR_CODIGO = """
SELECT
    i.codigo,
    i.titulo,
    TO_CHAR(i.fecha_emision, 'DD/MM/YYYY') AS fecha_emision,
    i.expediente,
    i.objeto,
    i.estado,
    a.nombre AS area,
    a.plantilla,
    s.nombre AS sede,
    s.provincia,
    s.entidad,
    sol.nombres AS solicitante,
    sol.dni AS solicitante_dni,
    sol.domicilio AS solicitante_domicilio,
    COALESCE(sol.domicilio_procesal, 'No registrado') AS domicilio_procesal,
    COALESCE(sol.casilla_sinoe, 'No registrada') AS casilla_sinoe,
    r.nombres AS responsable,
    r.cargo AS responsable_cargo,
    r.registro_icap
FROM informes i
INNER JOIN areas a ON i.area_id = a.id
INNER JOIN sedes s ON i.sede_id = s.id
INNER JOIN solicitantes sol ON i.solicitante_id = sol.id
INNER JOIN responsables r ON i.responsable_id = r.id
WHERE i.codigo = %s;
"""

SQL_LISTAR_INFORMES = """
SELECT
    i.codigo,
    i.expediente,
    i.titulo,
    TO_CHAR(i.fecha_emision, 'DD/MM/YYYY') AS fecha_emision,
    i.estado,
    a.nombre AS area,
    a.plantilla,
    s.nombre AS sede,
    sol.nombres AS solicitante,
    r.nombres AS responsable
FROM informes i
INNER JOIN areas a ON i.area_id = a.id
INNER JOIN sedes s ON i.sede_id = s.id
INNER JOIN solicitantes sol ON i.solicitante_id = sol.id
INNER JOIN responsables r ON i.responsable_id = r.id
ORDER BY i.codigo ASC;
"""


def obtener_encabezado_por_codigo(codigo: str) -> Optional[dict]:
    """Consulta el encabezado completo de un informe a partir de su codigo."""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(SQL_ENCABEZADO_POR_CODIGO, (codigo.strip().upper(),))
            return cur.fetchone()


def listar_informes() -> list[dict]:
    """Devuelve el listado resumido de todos los informes registrados en PostgreSQL."""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(SQL_LISTAR_INFORMES)
            return cur.fetchall()


def listar_plantillas() -> list[dict]:
    """Catálogo de formatos autorizados por el despacho."""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT nombre AS area, descripcion, plantilla
                FROM areas ORDER BY plantilla
            """)
            return cur.fetchall()


def listar_sedes() -> list[dict]:
    """Lista todas las sedes judiciales y notariales registradas."""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, nombre, provincia, entidad
                FROM sedes ORDER BY id ASC
            """)
            return cur.fetchall()


def listar_responsables() -> list[dict]:
    """Lista todos los abogados responsables registrados."""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, nombres, cargo, registro_icap, COALESCE(correo, '') AS correo
                FROM responsables ORDER BY id ASC
            """)
            return cur.fetchall()


def buscar_responsable_por_correo(correo: str) -> Optional[dict]:
    """Busca un abogado responsable por su correo electronico (insensible a mayusculas)."""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, nombres, cargo, registro_icap, correo
                FROM responsables
                WHERE LOWER(TRIM(correo)) = LOWER(TRIM(%s))
                LIMIT 1;
                """,
                (correo,),
            )
            return cur.fetchone()


def _calcular_siguiente_codigo(cur, anio: int) -> str:
    prefijo = f"INF-{anio}-"
    cur.execute(
        "SELECT codigo FROM informes WHERE codigo LIKE %s;",
        (f"{prefijo}%",),
    )
    max_num = 0
    for fila in cur.fetchall():
        sufijo = fila["codigo"][len(prefijo):]
        if sufijo.isdigit():
            max_num = max(max_num, int(sufijo))
    return f"{prefijo}{max_num + 1:03d}"


def obtener_siguiente_codigo(anio: int | None = None) -> str:
    """Sugiere el siguiente codigo correlativo INF-YYYY-NNN disponible."""
    anio_objetivo = anio or date.today().year
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            return _calcular_siguiente_codigo(cur, anio_objetivo)


def _resolver_area(cur, area_o_plantilla: str) -> dict:
    cur.execute("SELECT id, nombre, plantilla FROM areas ORDER BY plantilla;")
    filas = cur.fetchall()
    objetivo = _normalizar_clave(area_o_plantilla)
    for fila in filas:
        if objetivo in {
            _normalizar_clave(fila["nombre"]),
            _normalizar_clave(fila["plantilla"]),
            _normalizar_clave(fila["plantilla"].replace(".docx", "")),
        }:
            return fila
    disponibles = ", ".join(f["nombre"] for f in filas)
    raise ErrorDatosInforme(
        f"Especialidad o plantilla '{area_o_plantilla}' no reconocida. Disponibles: {disponibles}."
    )


def _resolver_sede(cur, sede: str) -> dict:
    cur.execute("SELECT id, nombre FROM sedes ORDER BY id;")
    filas = cur.fetchall()
    objetivo = _normalizar_clave(sede or "Puno")
    for fila in filas:
        if _normalizar_clave(fila["nombre"]) == objetivo:
            return fila
    disponibles = ", ".join(f["nombre"] for f in filas)
    raise ErrorDatosInforme(
        f"Sede '{sede}' no registrada. Disponibles: {disponibles}."
    )


def _resolver_responsable(cur, responsable: str, area_nombre: str) -> dict:
    cur.execute(
        "SELECT id, nombres, cargo, registro_icap, COALESCE(correo, '') AS correo FROM responsables ORDER BY id;"
    )
    filas = cur.fetchall()
    if not filas:
        raise ErrorDatosInforme("No hay abogados responsables registrados en la base de datos.")

    objetivo = _normalizar_clave(responsable)
    if objetivo:
        for fila in filas:
            if objetivo in {
                _normalizar_clave(fila["nombres"]),
                _normalizar_clave(fila["registro_icap"]),
                _normalizar_clave(fila["correo"]),
            } or objetivo in _normalizar_clave(fila["nombres"]):
                return fila
        raise ErrorDatosInforme(f"Abogado responsable '{responsable}' no encontrado.")

    # Si no se especifica responsable (ej. importacion CSV), seleccionar el especialista del area
    palabras_area = [p for p in _normalizar_clave(area_nombre).split(" ") if len(p) > 3]
    for fila in filas:
        cargo_norm = _normalizar_clave(fila["cargo"])
        if any(palabra in cargo_norm for palabra in palabras_area):
            return fila
    return filas[0]


def crear_informe(
    datos: dict,
    guardar_txt_cb: Optional[Callable[[str], None]] = None,
) -> dict:
    """
    Registra un nuevo caso en PostgreSQL (creando o actualizando al solicitante por DNI)
    y ejecuta guardar_txt_cb(codigo) antes de confirmar la transaccion para mantener
    consistencia entre la base de datos y el archivo <codigo>.txt.
    """
    dni = (datos.get("solicitante_dni") or "").strip()
    if not re.fullmatch(r"\d{8}", dni):
        raise ErrorDatosInforme("El DNI del solicitante debe tener exactamente 8 digitos numericos.")

    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            codigo = (datos.get("codigo") or "").strip().upper()
            if not codigo:
                fecha = datos["fecha_emision"]
                codigo = _calcular_siguiente_codigo(cur, fecha.year)

            cur.execute("SELECT 1 FROM informes WHERE codigo = %s;", (codigo,))
            if cur.fetchone() is not None:
                raise CodigoDuplicadoError(f"Ya existe un expediente con el codigo '{codigo}'.")

            area = _resolver_area(cur, datos.get("plantilla") or datos.get("area") or "")
            sede = _resolver_sede(cur, datos.get("sede") or "Puno")
            responsable = _resolver_responsable(cur, datos.get("responsable") or "", area["nombre"])

            domicilio_procesal = (datos.get("domicilio_procesal") or "").strip() or None
            casilla_sinoe = (datos.get("casilla_sinoe") or "").strip() or None

            cur.execute(
                """
                INSERT INTO solicitantes (nombres, dni, domicilio, domicilio_procesal, casilla_sinoe)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (dni) DO UPDATE SET
                    nombres = EXCLUDED.nombres,
                    domicilio = EXCLUDED.domicilio,
                    domicilio_procesal = COALESCE(EXCLUDED.domicilio_procesal, solicitantes.domicilio_procesal),
                    casilla_sinoe = COALESCE(EXCLUDED.casilla_sinoe, solicitantes.casilla_sinoe)
                RETURNING id;
                """,
                (
                    datos["solicitante"].strip(),
                    dni,
                    datos["solicitante_domicilio"].strip(),
                    domicilio_procesal,
                    casilla_sinoe,
                ),
            )
            solicitante_id = cur.fetchone()["id"]

            expediente = (datos.get("expediente") or "").strip() or "Por asignar"
            cur.execute(
                """
                INSERT INTO informes (
                    codigo, titulo, fecha_emision, expediente, objeto, estado,
                    area_id, sede_id, solicitante_id, responsable_id
                )
                VALUES (%s, %s, %s, %s, %s, 'LISTO', %s, %s, %s, %s);
                """,
                (
                    codigo,
                    datos["titulo"].strip(),
                    datos["fecha_emision"],
                    expediente,
                    datos["objeto"].strip(),
                    area["id"],
                    sede["id"],
                    solicitante_id,
                    responsable["id"],
                ),
            )

            if guardar_txt_cb is not None:
                guardar_txt_cb(codigo)

            cur.execute(SQL_ENCABEZADO_POR_CODIGO, (codigo,))
            creado = cur.fetchone()
        conn.commit()
        return creado
