"""Pruebas unitarias del Modulo 5: control de calidad, limpieza y reintentos de IA."""

import pytest

from modulo_5_ia import llm_service
from modulo_5_ia.quality import (
    ErrorCalidadSalidaIA,
    es_espanol_valido,
    extraer_y_validar_items,
    limpiar_texto_crudo,
)


def test_limpiar_texto_crudo_elimina_bloque_think_y_markdown():
    crudo = (
        "<think>Razonamiento interno del modelo que no debe aparecer.</think>\n"
        "**Conclusiones:**\n"
        "- Se acredita la titularidad registral del inmueble en la ciudad de Juliaca.\n"
        "- El ocupante permanece en el predio sin titulo vigente conforme al Codigo Civil.\n"
    )
    limpio = limpiar_texto_crudo(crudo)
    assert "<think>" not in limpio
    assert "Razonamiento interno" not in limpio
    assert "**" not in limpio


def test_extraer_y_validar_items_acepta_salida_espanol_correcta():
    salida = (
        "<think>pensando...</think>\n"
        "Conclusiones:\n"
        "- La solicitante acredita su identidad y la necesidad de otorgar poder notarial en Puno.\n"
        "- La documentacion presentada cumple con los requisitos del Decreto Legislativo 1049.\n"
        "- Se verifica la vigencia de los anexos registrales para elevar la minuta.\n"
    )
    items = extraer_y_validar_items(salida)
    assert len(items) == 3
    assert all(item.endswith(".") for item in items)


def test_extraer_y_validar_items_rechaza_texto_con_caracteres_chinos():
    salida_cjk = "- 根据法律规定，这是无效的输出，应该被拒绝。\n- Otro punto corto."
    assert es_espanol_valido(salida_cjk) is False
    with pytest.raises(ErrorCalidadSalidaIA):
        extraer_y_validar_items(salida_cjk)


def test_extraer_y_validar_items_rechaza_respuesta_vacia():
    with pytest.raises(ErrorCalidadSalidaIA):
        extraer_y_validar_items("   <think>solo pensamiento</think>  ")


def test_generar_seccion_reintenta_cuando_primer_intento_falla(monkeypatch):
    respuestas = iter([
        "Respuesta muy corta",
        (
            "- Presentar la demanda ante el juzgado competente adjuntando la partida registral.\n"
            "- Verificar el pago de los aranceles judiciales correspondientes al tramite.\n"
        ),
    ])

    monkeypatch.setattr(
        llm_service,
        "_llamar_ollama",
        lambda prompt, temperatura=0.3: next(respuestas),
    )

    items = llm_service.generar_seccion_con_reintento("recomendaciones", "prompt", max_reintentos=2)
    assert len(items) == 2
    assert items[0].startswith("Presentar la demanda")


def test_generar_seccion_lanza_error_tras_agotar_reintentos(monkeypatch):
    monkeypatch.setattr(
        llm_service,
        "_llamar_ollama",
        lambda prompt, temperatura=0.3: "",
    )
    with pytest.raises(llm_service.ErrorModeloIA):
        llm_service.generar_seccion_con_reintento("conclusiones", "prompt", max_reintentos=1)
