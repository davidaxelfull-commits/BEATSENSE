"""API de SONART BeatSense: recibe el formulario y coordina al agente."""

from pathlib import Path
from typing import List

import cv2
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from agente import construir_resultado
from procesamiento import procesar_imagenes


app = FastAPI(
    title="SONART BeatSense API",
    description="API académica para estimar la participación visual del público.",
    version="1.0.0",
)

# Live Server suele utilizar localhost o 127.0.0.1 en un puerto local.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

FORMATOS_PERMITIDOS = {".jpg", ".jpeg", ".png"}
TIPOS_PERMITIDOS = {"image/jpeg", "image/jpg", "image/png"}


def validar_texto(valor: str, nombre: str) -> str:
    """Evita aceptar campos obligatorios vacíos o compuestos por espacios."""
    valor_limpio = valor.strip()
    if not valor_limpio:
        raise HTTPException(status_code=422, detail=f"El campo '{nombre}' es obligatorio.")
    return valor_limpio


@app.get("/api/salud")
def comprobar_salud() -> dict:
    """Confirma que el servicio está disponible."""
    return {"estado": "ok", "servicio": "SONART BeatSense API"}


@app.post("/api/analizar-participacion")
async def analizar_participacion(
    evento: str = Form(...),
    tipo_evento: str = Form(...),
    genero_musical: str = Form(...),
    artista_dj: str = Form(...),
    hora_bloque: str = Form(...),
    asistentes_totales: int = Form(..., gt=0),
    imagenes: List[UploadFile] = File(...),
) -> dict:
    """Valida cuatro fotografías, las procesa y devuelve la decisión del agente."""
    evento = validar_texto(evento, "evento")
    validar_texto(tipo_evento, "tipo_evento")
    genero_musical = validar_texto(genero_musical, "genero_musical")
    validar_texto(artista_dj, "artista_dj")
    validar_texto(hora_bloque, "hora_bloque")

    if len(imagenes) != 4:
        raise HTTPException(
            status_code=422,
            detail="Se deben enviar exactamente 4 imágenes.",
        )

    contenidos = []
    for imagen in imagenes:
        extension = Path(imagen.filename or "").suffix.lower()
        if extension not in FORMATOS_PERMITIDOS or imagen.content_type not in TIPOS_PERMITIDOS:
            raise HTTPException(
                status_code=415,
                detail="Solo se permiten imágenes JPG, JPEG o PNG.",
            )

        contenido = await imagen.read()
        await imagen.close()
        if not contenido:
            raise HTTPException(status_code=400, detail="Una de las imágenes está vacía.")
        contenidos.append(contenido)

    try:
        metricas = procesar_imagenes(contenidos)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except cv2.error as error:
        raise HTTPException(
            status_code=400,
            detail="OpenCV no pudo procesar una de las imágenes.",
        ) from error

    return construir_resultado(evento, genero_musical, metricas)
