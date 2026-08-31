"""Procesamiento visual sencillo para el prototipo académico SONART BeatSense."""

from typing import Dict, List

import cv2
import numpy as np


# Parámetros transparentes, equivalentes a los utilizados en el notebook.
ANCHO_NORMALIZADO = 640
ALTO_NORMALIZADO = 480
PERSONAS_REFERENCIA_ZONA = 50
CAMBIO_REFERENCIA_PORCENTAJE = 25


def leer_imagen(contenido: bytes) -> np.ndarray:
    """Decodifica una fotografía recibida por la API."""
    arreglo = np.frombuffer(contenido, dtype=np.uint8)
    imagen = cv2.imdecode(arreglo, cv2.IMREAD_COLOR)

    if imagen is None:
        raise ValueError("No fue posible leer una de las fotografías.")

    return imagen


def normalizar_imagen(imagen: np.ndarray) -> np.ndarray:
    """Ajusta todas las fotografías al mismo tamaño para compararlas."""
    return cv2.resize(
        imagen,
        (ANCHO_NORMALIZADO, ALTO_NORMALIZADO),
        interpolation=cv2.INTER_AREA,
    )


def detectar_personas(imagen: np.ndarray, detector: cv2.HOGDescriptor) -> int:
    """Realiza una detección aproximada mediante el descriptor HOG de OpenCV."""
    rectangulos, _ = detector.detectMultiScale(
        imagen,
        winStride=(8, 8),
        padding=(8, 8),
        scale=1.05,
    )
    return len(rectangulos)


def calcular_cambios_visuales(imagenes: List[np.ndarray]) -> List[float]:
    """Calcula el porcentaje de cambio entre cada par consecutivo."""
    grises = [
        cv2.GaussianBlur(cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY), (5, 5), 0)
        for imagen in imagenes
    ]
    cambios = []

    for actual, siguiente in zip(grises, grises[1:]):
        diferencia = cv2.absdiff(actual, siguiente)
        _, mascara = cv2.threshold(diferencia, 25, 255, cv2.THRESH_BINARY)
        porcentaje = (cv2.countNonZero(mascara) / mascara.size) * 100
        cambios.append(float(porcentaje))

    return cambios


def procesar_imagenes(contenidos: List[bytes]) -> Dict[str, float]:
    """Obtiene los indicadores visuales y sus puntajes de 0 a 100."""
    imagenes = [normalizar_imagen(leer_imagen(contenido)) for contenido in contenidos]

    detector = cv2.HOGDescriptor()
    detector.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    conteos = [detectar_personas(imagen, detector) for imagen in imagenes]
    cambios = calcular_cambios_visuales(imagenes)

    promedio_personas = float(np.mean(conteos))
    promedio_cambio = float(np.mean(cambios))
    puntaje_presencia = min(
        (promedio_personas / PERSONAS_REFERENCIA_ZONA) * 100,
        100.0,
    )
    puntaje_actividad = min(
        (promedio_cambio / CAMBIO_REFERENCIA_PORCENTAJE) * 100,
        100.0,
    )

    # El notebook asigna mayor peso a la actividad visual.
    puntaje_participacion = (0.40 * puntaje_presencia) + (0.60 * puntaje_actividad)

    return {
        "personas_visibles_promedio": promedio_personas,
        "cambio_visual_promedio": promedio_cambio,
        "puntaje_presencia": puntaje_presencia,
        "puntaje_actividad": puntaje_actividad,
        "puntaje_participacion": puntaje_participacion,
    }
