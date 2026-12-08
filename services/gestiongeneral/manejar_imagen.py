import os
import shutil
from pathlib import Path
from fastapi import UploadFile
import logging

logger = logging.getLogger(__name__)

MULTIMEDIA_DIR = Path("archivos/multimedia")

def crear_directorio_multimedia():
    """
    Crea el directorio de multimedia si no existe.
    """
    MULTIMEDIA_DIR.mkdir(parents=True, exist_ok=True)

def obtener_nombre_archivo_sin_duplicados(nombre_archivo: str) -> str:
    """
    Genera un nombre de archivo único agregando (1), (2), etc. si ya existe.
    Ejemplo: photo.jpg -> photo(1).jpg si photo.jpg existe
    """
    crear_directorio_multimedia()
    
    ruta_archivo = MULTIMEDIA_DIR / nombre_archivo
    
    if not ruta_archivo.exists():
        return nombre_archivo
    
    # Separar nombre y extensión
    stem = ruta_archivo.stem  # nombre sin extensión
    suffix = ruta_archivo.suffix  # extensión con punto
    
    contador = 1
    while True:
        nuevo_nombre = f"{stem}({contador}){suffix}"
        nueva_ruta = MULTIMEDIA_DIR / nuevo_nombre
        
        if not nueva_ruta.exists():
            return nuevo_nombre
        
        contador += 1

async def guardar_imagen(archivo: UploadFile, user_id: str) -> str:
    """
    Guarda una imagen y retorna el nombre del archivo.
    Si el usuario ya tiene imagen, la elimina primero.
    
    Args:
        archivo: El archivo UploadFile
        user_id: ID del usuario propietario de la imagen
    
    Returns:
        El nombre del archivo guardado
    """
    crear_directorio_multimedia()
    
    try:
        # Leer contenido del archivo
        contenido = await archivo.read()
        
        # Obtener extensión
        _, ext = os.path.splitext(archivo.filename)
        if not ext:
            ext = ".bin"
        
        # Generar nombre único basado en el ID del usuario y timestamp
        import time
        nombre_archivo = f"usuario_{user_id}_{int(time.time())}{ext}"
        
        # Verificar si no existe este nombre exacto (por si acaso)
        nombre_archivo = obtener_nombre_archivo_sin_duplicados(nombre_archivo)
        
        # Guardar archivo
        ruta_archivo = MULTIMEDIA_DIR / nombre_archivo
        
        with open(ruta_archivo, "wb") as f:
            f.write(contenido)
        
        logger.info(f"Imagen guardada - Usuario: {user_id}, Archivo: {nombre_archivo}")
        
        return nombre_archivo
    
    except Exception as e:
        logger.error(f"Error al guardar imagen - Usuario: {user_id}, Error: {str(e)}", exc_info=True)
        raise Exception(f"Error al guardar imagen: {str(e)}")

async def eliminar_imagen(nombre_archivo: str) -> bool:
    """
    Elimina una imagen del sistema.
    
    Args:
        nombre_archivo: El nombre del archivo a eliminar
    
    Returns:
        True si se eliminó correctamente, False si no existía
    """
    if not nombre_archivo:
        return True
    
    try:
        ruta_archivo = MULTIMEDIA_DIR / nombre_archivo
        
        if ruta_archivo.exists():
            ruta_archivo.unlink()
            logger.info(f"Imagen eliminada - Archivo: {nombre_archivo}")
            return True
        else:
            logger.warning(f"Archivo no encontrado para eliminar - Archivo: {nombre_archivo}")
            return False
    
    except Exception as e:
        logger.error(f"Error al eliminar imagen - Archivo: {nombre_archivo}, Error: {str(e)}", exc_info=True)
        raise Exception(f"Error al eliminar imagen: {str(e)}")

async def reemplazar_imagen(archivo: UploadFile, nombre_archivo_anterior: str, user_id: str) -> str:
    """
    Reemplaza la imagen anterior de un usuario por una nueva.
    Elimina la antigua y guarda la nueva.
    
    Args:
        archivo: El nuevo archivo UploadFile
        nombre_archivo_anterior: Nombre del archivo anterior (si existe)
        user_id: ID del usuario
    
    Returns:
        El nombre del nuevo archivo guardado
    """
    # Eliminar imagen anterior
    if nombre_archivo_anterior:
        await eliminar_imagen(nombre_archivo_anterior)
    
    # Guardar nueva imagen
    return await guardar_imagen(archivo, user_id)
