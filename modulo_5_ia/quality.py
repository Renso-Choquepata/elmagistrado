"""Modulo 5: Control de calidad, limpieza y validacion de la salida de Qwen3-1.7B."""

import re


class ErrorCalidadSalidaIA(Exception):
    """Se lanza cuando la salida del modelo no cumple los criterios de calidad."""


# Patrones para limpiar ruido comun en modelos de lenguaje (como <think> en Qwen3)
PATRON_THINK = re.compile(r"<think>.*?</think>", flags=re.DOTALL | re.IGNORECASE)
PATRON_THINK_ABIERTO = re.compile(r"<think>.*$", flags=re.DOTALL | re.IGNORECASE)
PATRON_CJK = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff]")
PATRON_PREFIJO_ITEM = re.compile(r"^(?:\s*(?:[-*•]+|\d+[.)]))+\s*")
PATRON_ENCABEZADO_BASURA = re.compile(
    r"^(?:claro|aqui\s+tienes|a\s+continuacion|conclusiones|recomendaciones|"
    r"estas\s+son|se\s+presentan|por\s+supuesto)\b",
    flags=re.IGNORECASE,
)

PALABRAS_ESPANOL = {
    "el", "la", "los", "las", "de", "del", "en", "por", "para", "con",
    "que", "se", "al", "un", "una", "su", "sus", "ante", "mediante", "conforme",
}


def limpiar_texto_crudo(texto: str) -> str:
    """Elimina bloques <think>, etiquetas markdown y espacios sobrantes."""
    limpio = PATRON_THINK.sub("", texto)
    limpio = PATRON_THINK_ABIERTO.sub("", limpio)
    limpio = limpio.replace("```", "").replace("**", "").replace("__", "")
    return limpio.strip()


def es_espanol_valido(texto: str) -> bool:
    """Verifica que el texto no contenga caracteres chinos/japoneses y use vocabulario espanol."""
    if PATRON_CJK.search(texto):
        return False
    palabras = re.findall(r"[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ]+", texto.lower())
    if len(palabras) < 8:
        return False
    coincidencias = sum(1 for p in palabras if p in PALABRAS_ESPANOL)
    return coincidencias >= 2


def recortar_longitud(texto: str, max_caracteres: int) -> str:
    """Limita un punto a max_caracteres sin cortar palabras a la mitad."""
    if len(texto) <= max_caracteres:
        return texto
    recorte = texto[: max_caracteres - 1].rsplit(" ", 1)[0].rstrip(",;:")
    return recorte + "."


def extraer_y_validar_items(
    texto_crudo: str,
    min_items: int = 2,
    max_items: int = 4,
    max_caracteres_item: int = 380,
) -> list[str]:
    """
    Limpia la respuesta del modelo, extrae los puntos individuales y valida:
    - Idioma espanol valido (sin filtracion de caracteres CJK).
    - Longitud controlada por punto.
    - Cantidad minima de puntos utiles.
    """
    limpio = limpiar_texto_crudo(texto_crudo)
    if not limpio:
        raise ErrorCalidadSalidaIA("El modelo devolvio una respuesta vacia.")

    if not es_espanol_valido(limpio):
        raise ErrorCalidadSalidaIA(
            "La salida del modelo no cumple el criterio de idioma espanol valido."
        )

    items: list[str] = []
    for linea in limpio.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        linea = PATRON_PREFIJO_ITEM.sub("", linea).strip()
        if not linea or len(linea) < 25:
            continue
        if PATRON_ENCABEZADO_BASURA.match(linea) and linea.endswith(":"):
            continue
        if not linea.endswith((".", "!", "?")):
            linea += "."
        items.append(recortar_longitud(linea, max_caracteres_item))
        if len(items) >= max_items:
            break

    if len(items) < min_items:
        raise ErrorCalidadSalidaIA(
            f"La salida del modelo solo produjo {len(items)} punto(s) valido(s); se requieren al menos {min_items}."
        )

    return items
