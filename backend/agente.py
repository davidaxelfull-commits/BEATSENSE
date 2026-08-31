"""Reglas de decisión del agente académico SONART BeatSense."""

from typing import Dict


def evaluar_participacion(puntaje: float) -> Dict[str, str]:
    """Clasifica el puntaje y produce una recomendación comprensible."""
    if puntaje < 30:
        return {
            "clasificacion": "PARTICIPACIÓN BAJA",
            "regla_aplicada": "Puntaje menor a 30/100",
            "recomendacion": (
                "Revisar el repertorio, la animación o el horario del bloque musical."
            ),
        }

    if puntaje <= 60:
        return {
            "clasificacion": "PARTICIPACIÓN MODERADA",
            "regla_aplicada": "Puntaje entre 30 y 60/100",
            "recomendacion": (
                "Mantener el género musical y reforzar la interacción con el público."
            ),
        }

    return {
        "clasificacion": "PARTICIPACIÓN ALTA",
        "regla_aplicada": "Puntaje superior a 60/100",
        "recomendacion": (
            "Mantener el género musical y considerar ampliar su duración en eventos similares."
        ),
    }


def construir_resultado(evento: str, genero_musical: str, metricas: Dict[str, float]) -> Dict:
    """Combina los indicadores visuales con la decisión final del agente."""
    decision = evaluar_participacion(metricas["puntaje_participacion"])

    return {
        "evento": evento,
        "genero_musical": genero_musical,
        "imagenes_analizadas": 4,
        "personas_visibles_promedio": round(metricas["personas_visibles_promedio"], 2),
        "cambio_visual_promedio": round(metricas["cambio_visual_promedio"], 2),
        "puntaje_presencia": round(metricas["puntaje_presencia"], 2),
        "puntaje_actividad": round(metricas["puntaje_actividad"], 2),
        "puntaje_participacion": round(metricas["puntaje_participacion"], 2),
        **decision,
    }
