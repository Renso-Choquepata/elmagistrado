"""Pruebas de integracion de Modulo 3 (docxtpl) y Modulo 4 (FastAPI)."""

from docx import Document
from fastapi import HTTPException
import pytest

from modulo_3_plantilla_docx.generator import generar_documento_docx
from modulo_4_api import routes
from modulo_5_ia.llm_service import ErrorModeloIA


ENCABEZADO_EJEMPLO = {
    "codigo": "INF-2026-001",
    "titulo": "Informe Juridico sobre Otorgamiento de Poder Especial Notarial",
    "fecha_emision": "10/04/2026",
    "expediente": "NOT-2026-00112",
    "objeto": "Otorgamiento de poder judicial amplio con facultades especiales",
    "estado": "LISTO",
    "area": "Notarial",
    "plantilla": "01_notarial.docx",
    "sede": "Puno",
    "provincia": "Puno",
    "entidad": "Corte Superior de Justicia de Puno / Notaria Publica de Puno",
    "solicitante": "Carmen Rosa Ccopa Choque",
    "solicitante_dni": "43814113",
    "solicitante_domicilio": "Jr. Cajamarca N.° 926, Puno",
    "domicilio_procesal": "Jr. Puno N.° 410, Puno",
    "casilla_sinoe": "11420",
    "responsable": "Abog. Maribel Quispe Condori",
    "responsable_cargo": "Abogada Especialista en Derecho Notarial",
    "registro_icap": "Reg. ICAP N.° 0104",
}


def test_generar_documento_docx_renderiza_sin_marcadores_residuales(tmp_path):
    conclusiones = ["Se acredita el sustento juridico del poder notarial en la sede de Puno."]
    recomendaciones = ["Presentar la minuta firmada ante la Notaria Publica correspondiente."]

    ruta = generar_documento_docx(
        encabezado=ENCABEZADO_EJEMPLO,
        cuerpo_parrafos=["PRIMERO.- Antecedente de prueba verificado en expediente."],
        conclusiones=conclusiones,
        recomendaciones=recomendaciones,
        salida_dir=tmp_path,
    )
    assert ruta.is_file()
    doc = Document(str(ruta))
    texto = "\n".join(p.text for p in doc.paragraphs)
    assert "{{" not in texto and "{%" not in texto
    assert conclusiones[0] in texto
    assert recomendaciones[0] in texto


def test_endpoint_salud_reporta_postgresql_y_ollama(monkeypatch):
    monkeypatch.setattr(routes, "verificar_conexion", lambda: True)
    monkeypatch.setattr(
        routes,
        "verificar_ollama",
        lambda: {"activo": True, "modelo": "qwen3:1.7b", "modelo_disponible": True},
    )
    res = routes.consultar_salud()
    assert res.postgresql == "conectado"
    assert res.ollama == "disponible"
    assert res.modelo_ia == "qwen3:1.7b"


def test_endpoint_generar_devuelve_404_si_codigo_no_existe_en_bd(monkeypatch):
    monkeypatch.setattr(routes, "obtener_encabezado_por_codigo", lambda c: None)
    with pytest.raises(HTTPException) as exc_info:
        routes.generar_informe_con_vista_previa("INF-9999-999")
    assert exc_info.value.status_code == 404


def test_endpoint_generar_devuelve_422_si_txt_vacio(monkeypatch):
    monkeypatch.setattr(routes, "obtener_encabezado_por_codigo", lambda c: ENCABEZADO_EJEMPLO)
    with pytest.raises(HTTPException) as exc_info:
        routes.generar_informe_con_vista_previa("INF-2026-007")
    assert exc_info.value.status_code == 422


def test_endpoint_generar_devuelve_502_si_falla_modelo_ia(monkeypatch):
    monkeypatch.setattr(routes, "obtener_encabezado_por_codigo", lambda c: ENCABEZADO_EJEMPLO)

    def fallar_ia(_enc, _cuerpo):
        raise ErrorModeloIA("Ollama sin conexion")

    monkeypatch.setattr(routes, "generar_conclusiones_y_recomendaciones", fallar_ia)
    with pytest.raises(HTTPException) as exc_info:
        routes.generar_informe_con_vista_previa("INF-2026-001")
    assert exc_info.value.status_code == 502
