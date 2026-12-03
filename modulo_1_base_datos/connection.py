"""Modulo 1: Gestion de conexiones a PostgreSQL local."""

import psycopg
from psycopg.rows import dict_row

from config import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER


def obtener_conexion() -> psycopg.Connection:
    """Abre y retorna una conexion a PostgreSQL con resultados en formato diccionario."""
    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        row_factory=dict_row,
    )


def verificar_conexion() -> bool:
    """Comprueba si el servidor PostgreSQL local responde correctamente."""
    try:
        with obtener_conexion() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                return cur.fetchone() is not None
    except psycopg.Error:
        return False
