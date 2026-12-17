"""Modulo 1: Consultas SQL para extraer los datos del encabezado de informes."""

from typing import Optional

from modulo_1_base_datos.connection import obtener_conexion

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
