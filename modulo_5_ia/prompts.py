"""Modulo 5: Prompts independientes en espanol para Conclusiones y Recomendaciones."""

SYSTEM_PROMPT_LEGAL = (
    "Eres un abogado redactor peruano especialista en informes juridicos y notariales. "
    "Responde UNICAMENTE en espanol formal, claro y preciso. "
    "No incluyas saludos, titulos, explicaciones previas ni comentarios finales. "
    "Entrega exactamente 3 puntos concretos, uno por linea, comenzando cada linea con '- '."
)


def construir_prompt_conclusiones(encabezado: dict, cuerpo_texto: str) -> str:
    """Construye el prompt independiente dedicado exclusivamente a CONCLUSIONES."""
    return (
        "Redacta exactamente 3 CONCLUSIONES juridicas basadas unicamente en el siguiente informe.\n"
        "Reglas estrictas:\n"
        "- Cada conclusion debe sintetizar un hecho acreditado, situacion legal o sustento normativo del caso.\n"
        "- NO redactes recomendaciones ni acciones futuras (eso corresponde a otra seccion).\n"
        "- Cada punto debe tener entre 15 y 45 palabras, en una sola oracion clara.\n"
        "- Comienza cada linea con '- ' y escribe solo en espanol.\n\n"
        f"Area juridica: {encabezado['area']}\n"
        f"Sede: {encabezado['sede']} ({encabezado['provincia']})\n"
        f"Titulo: {encabezado['titulo']}\n"
        f"Objeto: {encabezado['objeto']}\n"
        f"Contenido del informe:\n{cuerpo_texto}\n\n"
        "Escribe ahora las 3 conclusiones:"
    )


def construir_prompt_recomendaciones(encabezado: dict, cuerpo_texto: str) -> str:
    """Construye el prompt independiente dedicado exclusivamente a RECOMENDACIONES."""
    return (
        "Redacta exactamente 3 RECOMENDACIONES practicas y procesales basadas unicamente en el siguiente informe.\n"
        "Reglas estrictas:\n"
        "- Cada recomendacion debe indicar una accion concreta a ejecutar (empieza con verbo en infinitivo, "
        "por ejemplo: Presentar, Verificar, Solicitar, Adjuntar, Notificar).\n"
        "- NO repitas el resumen de hechos ni conclusiones; enfocate solo en pasos a seguir.\n"
        "- Cada punto debe tener entre 15 y 45 palabras, en una sola oracion clara.\n"
        "- Comienza cada linea con '- ' y escribe solo en espanol.\n\n"
        f"Area juridica: {encabezado['area']}\n"
        f"Entidad: {encabezado['entidad']}\n"
        f"Titulo: {encabezado['titulo']}\n"
        f"Objeto: {encabezado['objeto']}\n"
        f"Contenido del informe:\n{cuerpo_texto}\n\n"
        "Escribe ahora las 3 recomendaciones:"
    )
