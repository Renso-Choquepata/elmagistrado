"""Modulo 5: Cliente local para Qwen3-1.7B (Ollama) con reintentos y control de errores."""

import httpx

from config import OLLAMA_MAX_REINTENTOS, OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_URL
from modulo_5_ia.prompts import (
    SYSTEM_PROMPT_LEGAL,
    construir_prompt_conclusiones,
    construir_prompt_recomendaciones,
)
from modulo_5_ia.quality import ErrorCalidadSalidaIA, extraer_y_validar_items


class ErrorModeloIA(Exception):
    """Error producido cuando Ollama o Qwen3-1.7B no responden o fallan tras reintentos."""


def verificar_ollama(url: str = OLLAMA_URL, modelo: str = OLLAMA_MODEL) -> dict:
    """Comprueba si el servicio local de Ollama esta activo y tiene cargado qwen3:1.7b."""
    try:
        resp = httpx.get(f"{url.rstrip('/')}/api/tags", timeout=3.0)
        resp.raise_for_status()
        modelos = [m.get("name", "") for m in resp.json().get("models", [])]
        disponible = any(m == modelo or m.startswith(f"{modelo}:") for m in modelos)
        return {
            "activo": True,
            "modelo": modelo,
            "modelo_disponible": disponible,
        }
    except httpx.HTTPError:
        return {
            "activo": False,
            "modelo": modelo,
            "modelo_disponible": False,
        }


def _llamar_ollama(
    prompt_usuario: str,
    temperatura: float = 0.3,
    url: str = OLLAMA_URL,
    modelo: str = OLLAMA_MODEL,
    timeout: float = OLLAMA_TIMEOUT,
) -> str:
    """Realiza una invocacion local a Ollama (/api/chat) con el modelo Qwen3-1.7B."""
    payload = {
        "model": modelo,
        "stream": False,
        "think": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT_LEGAL},
            {"role": "user", "content": prompt_usuario},
        ],
        "options": {
            "temperature": temperatura,
            "num_predict": 260,
            "repeat_penalty": 1.15,
        },
    }
    try:
        resp = httpx.post(
            f"{url.rstrip('/')}/api/chat",
            json=payload,
            timeout=timeout,
        )
        resp.raise_for_status()
        datos = resp.json()
        return datos.get("message", {}).get("content", "")
    except httpx.TimeoutException as exc:
        raise ErrorModeloIA(
            f"El modelo local '{modelo}' excedio el tiempo limite ({timeout:.0f} s)."
        ) from exc
    except httpx.HTTPError as exc:
        raise ErrorModeloIA(
            f"No se pudo comunicar con Ollama en {url}. Verifica que Ollama este activo y tenga '{modelo}'."
        ) from exc


def generar_seccion_con_reintento(
    nombre_seccion: str,
    prompt_usuario: str,
    max_reintentos: int = OLLAMA_MAX_REINTENTOS,
) -> list[str]:
    """Genera una seccion con Qwen3-1.7B y reintenta automaticamente ante fallas de calidad."""
    ultimo_error = ""
    for intento in range(max_reintentos + 1):
        temperatura = 0.3 if intento == 0 else 0.45
        try:
            salida_cruda = _llamar_ollama(prompt_usuario, temperatura=temperatura)
            return extraer_y_validar_items(salida_cruda)
        except (ErrorCalidadSalidaIA, ErrorModeloIA) as exc:
            ultimo_error = str(exc)

    raise ErrorModeloIA(
        f"No se pudo generar '{nombre_seccion}' tras {max_reintentos + 1} intento(s): {ultimo_error}"
    )


def generar_conclusiones_y_recomendaciones(
    encabezado: dict,
    cuerpo_parrafos: list[str],
) -> dict[str, list[str]]:
    """
    Ejecuta dos generaciones independientes con Qwen3-1.7B local:
    1) Conclusiones del caso.
    2) Recomendaciones procesales/practicas.
    """
    cuerpo_texto = "\n\n".join(cuerpo_parrafos)

    prompt_conclusiones = construir_prompt_conclusiones(encabezado, cuerpo_texto)
    conclusiones = generar_seccion_con_reintento("conclusiones", prompt_conclusiones)

    prompt_recomendaciones = construir_prompt_recomendaciones(encabezado, cuerpo_texto)
    recomendaciones = generar_seccion_con_reintento("recomendaciones", prompt_recomendaciones)

    return {
        "conclusiones": conclusiones,
        "recomendaciones": recomendaciones,
    }
