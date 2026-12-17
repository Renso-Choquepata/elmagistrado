"""Modulo 2: Lectura y validacion de archivos de texto por codigo de informe."""

import re
from pathlib import Path

from config import TEXTOS_DIR
from modulo_2_lectura_txt.exceptions import (
    ArchivoNoEncontradoError,
    ArchivoVacioError,
    CodificacionInvalidaError,
    CodigoInformeInvalidoError,
)

PATRON_CODIGO = re.compile(r"^[A-Z0-9-]+$")


def validar_codigo(codigo: str) -> str:
    """Normaliza y valida el codigo para evitar rutas maliciosas o caracteres invalidos."""
    codigo_limpio = codigo.strip().upper()
    if not codigo_limpio or not PATRON_CODIGO.fullmatch(codigo_limpio):
        raise CodigoInformeInvalidoError(
            f"El codigo '{codigo}' no es valido. Use solo letras, numeros y guiones (ej. INF-2026-001)."
        )
    return codigo_limpio


def leer_cuerpo_txt(codigo: str, carpeta_textos: Path = TEXTOS_DIR) -> list[str]:
    """
    Lee el archivo <codigo>.txt en UTF-8 y retorna una lista de parrafos limpios.

    Errores controlados:
    - CodigoInformeInvalidoError: formato invalido o intento de ruta externa.
    - ArchivoNoEncontradoError: el archivo no existe.
    - CodificacionInvalidaError: el archivo no es UTF-8 valido.
    - ArchivoVacioError: el archivo esta vacio o solo tiene espacios.
    """
    codigo_valido = validar_codigo(codigo)
    directorio_base = carpeta_textos.resolve()
    ruta_archivo = (directorio_base / f"{codigo_valido}.txt").resolve()

    if directorio_base not in ruta_archivo.parents or not ruta_archivo.is_file():
        raise ArchivoNoEncontradoError(
            f"No se encontro el archivo de texto '{codigo_valido}.txt' en {directorio_base}."
        )

    try:
        contenido = ruta_archivo.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise CodificacionInvalidaError(
            f"El archivo '{codigo_valido}.txt' tiene una codificacion invalida (se requiere UTF-8)."
        ) from exc

    if not contenido.strip():
        raise ArchivoVacioError(
            f"El archivo '{codigo_valido}.txt' se encuentra vacio y no contiene cuerpo para el informe."
        )

    # Normalizar saltos de linea y separar en parrafos no vacios
    contenido_normalizado = contenido.replace("\r\n", "\n").replace("\r", "\n")
    parrafos = [linea.strip() for linea in contenido_normalizado.split("\n") if linea.strip()]
    return parrafos


def guardar_cuerpo_txt(
    codigo: str,
    contenido: str,
    carpeta_textos: Path = TEXTOS_DIR,
) -> Path:
    """
    Valida y guarda los antecedentes del informe en <codigo>.txt usando UTF-8.
    """
    codigo_valido = validar_codigo(codigo)
    texto_limpio = contenido.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not texto_limpio:
        raise ArchivoVacioError(
            "Los antecedentes del caso no pueden estar vacios."
        )

    parrafos = [linea.strip() for linea in texto_limpio.split("\n") if linea.strip()]
    if not parrafos:
        raise ArchivoVacioError(
            "Los antecedentes del caso no pueden estar vacios."
        )

    carpeta_textos.mkdir(parents=True, exist_ok=True)
    directorio_base = carpeta_textos.resolve()
    ruta_archivo = (directorio_base / f"{codigo_valido}.txt").resolve()
    if directorio_base not in ruta_archivo.parents:
        raise CodigoInformeInvalidoError(f"El codigo '{codigo}' produce una ruta invalida.")

    ruta_archivo.write_text("\n\n".join(parrafos) + "\n", encoding="utf-8")
    return ruta_archivo
