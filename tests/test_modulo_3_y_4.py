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


@pytest.fixture
def registro(monkeypatch, tmp_path):
    encabezado = {**ENCABEZADO_EJEMPLO, "titulo": "Asunto A & B <revisión>"}
    monkeypatch.setattr(routes, "SALIDA_DIR", tmp_path)
    monkeypatch.setattr(routes, "obtener_encabezado_por_codigo", lambda _: encabezado)
    monkeypatch.setattr(routes, "listar_informes", lambda: [encabezado])
    monkeypatch.setattr(routes, "listar_plantillas", lambda: [{"plantilla": "02_civil.docx"}])
    return encabezado


def test_vista_borrador_renderiza_otra_plantilla_sin_escribir(registro, tmp_path):
    vista = routes.visualizar_documento(registro["codigo"], "02_civil.docx")
    assert registro["titulo"] in vista.bloques
    assert any("INFORME PROCESAL CIVIL" in p for p in vista.bloques)
    assert ["EXPEDIENTE JUDICIAL", registro["expediente"]] in vista.bloques[5]
    assert "{{" not in str(vista.bloques)
    assert "Por generar" in str(vista.bloques)
    assert registro["plantilla"] == "01_notarial.docx"
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("ruta", [routes.visualizar_documento, routes.generar_informe_con_vista_previa])
def test_rechaza_plantillas_ajenas_al_catalogo(registro, ruta):
    with pytest.raises(HTTPException) as error:
        ruta(registro["codigo"], "../salida/INF-2026-001.docx")
    assert error.value.status_code == 422


def test_vista_guardada_usa_el_word_real_y_no_el_txt(registro, tmp_path, monkeypatch):
    codigo = registro["codigo"]
    assert not routes.obtener_lista_informes()[0]["generado"]
    with pytest.raises(HTTPException) as error:
        routes.visualizar_documento(codigo)
    assert error.value.status_code == 404
    generar_documento_docx(
        registro, ["Cuerpo guardado"], ["Conclusión guardada"], ["Revisión"], salida_dir=tmp_path
    )
    monkeypatch.setattr(routes, "leer_cuerpo_txt", lambda _: ["Texto actualizado"])
    assert routes.obtener_lista_informes()[0]["generado"]
    assert routes.consultar_antecedentes(codigo) == ["Texto actualizado"]
    vista = routes.visualizar_documento(codigo)
    assert "Cuerpo guardado" in vista.bloques
    assert "- Conclusión guardada" in vista.bloques
    assert "Texto actualizado" not in vista.bloques


def test_generacion_con_formato_elegido_no_cambia_el_registro(registro, tmp_path, monkeypatch):
    monkeypatch.setattr(
        routes, "generar_conclusiones_y_recomendaciones",
        lambda *_: {"conclusiones": ["Prueba"], "recomendaciones": ["Revisar"]},
    )
    monkeypatch.setattr(
        routes, "generar_documento_docx",
        lambda **datos: generar_documento_docx(**datos, salida_dir=tmp_path),
    )
    res = routes.generar_informe_con_vista_previa(registro["codigo"], "02_civil.docx")
    assert res.plantilla == "02_civil.docx"
    assert registro["plantilla"] == "01_notarial.docx"
    vista = routes.visualizar_documento(res.codigo)
    assert any("INFORME PROCESAL CIVIL" in p for p in vista.bloques)
