"""Pruebas unitarias del Modulo 2: lectura de archivos .txt y manejo de errores."""

import pytest

from modulo_2_lectura_txt.exceptions import (
    ArchivoNoEncontradoError,
    ArchivoVacioError,
    CodificacionInvalidaError,
    CodigoInformeInvalidoError,
)
from modulo_2_lectura_txt.reader import leer_cuerpo_txt, validar_codigo


def test_validar_codigo_normaliza_mayusculas():
    assert validar_codigo("  inf-2026-001 ") == "INF-2026-001"


@pytest.mark.parametrize("codigo_invalido", ["", "   ", "../secreto", "INF 2026", "INF/001"])
def test_validar_codigo_rechaza_formato_invalido(codigo_invalido):
    with pytest.raises(CodigoInformeInvalidoError):
        validar_codigo(codigo_invalido)


@pytest.mark.parametrize(
    "codigo",
    ["INF-2026-001", "INF-2026-002", "INF-2026-003", "INF-2026-004", "INF-2026-005"],
)
def test_leer_cuerpo_txt_casos_validos(codigo):
    parrafos = leer_cuerpo_txt(codigo)
    assert len(parrafos) >= 3
    assert parrafos[0].startswith("PRIMERO.-")


def test_leer_cuerpo_txt_archivo_inexistente():
    with pytest.raises(ArchivoNoEncontradoError):
        leer_cuerpo_txt("INF-2026-006")


def test_leer_cuerpo_txt_archivo_vacio():
    with pytest.raises(ArchivoVacioError):
        leer_cuerpo_txt("INF-2026-007")


def test_leer_cuerpo_txt_codificacion_invalida():
    with pytest.raises(CodificacionInvalidaError):
        leer_cuerpo_txt("INF-2026-008")
