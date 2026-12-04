import httpx
import asyncio

from services.funcioneskeycloak.get_admin_base_url import get_admin_base_url
from services.funcioneskeycloak.get_admin_token import get_admin_token
from config.db import SessionLocal
from models.usuarios import Usuarios

def obtener_campo_usuario(user_id: str, campo: str):
    """
    Obtiene un campo específico del usuario desde la base de datos.
    """
    valor = None
    
    try:
        db = SessionLocal()
        usuario_db = db.query(Usuarios).filter(Usuarios.id == user_id).first()
        db.close()
        
        if usuario_db:
            valor = getattr(usuario_db, campo, None)
    
    except Exception:
        pass
    
    return valor

async def obtener_grupos_usuario(client: httpx.AsyncClient, user_id: str, headers: dict):
    """
    Obtiene los grupos de un usuario específico.
    """
    grupos_url = f"{get_admin_base_url()}/users/{user_id}/groups"
    
    try:
        response = await client.get(
            grupos_url,
            headers=headers
        )
        response.raise_for_status()
        
        grupos = [
            {"nombre": grupo.get("name")}
            for grupo in response.json()
        ]
        return grupos
    except Exception:
        return []

async def obtener_detalle_usuario(user_id: str):
    """
    Obtiene los detalles de un usuario específico del sistema de RRHH.
    Combina datos de Keycloak (email, nombre, apellido) con datos de la BD (DNI, legajo, limite).
    """
    
    GRUPOS_PERMITIDOS = {"GRUPO_ENCARGADOS_RRHH", "GRUPO_EMPLEADOS"}
    
    try:
        token = await get_admin_token()
        
        headers = {
            "Authorization": f"Bearer {token}"
        }
        
        url = f"{get_admin_base_url()}/users/{user_id}"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers=headers
            )
            
            response.raise_for_status()
            usuario = response.json()
        
        async with httpx.AsyncClient() as client:
            grupos = await obtener_grupos_usuario(client, user_id, headers)
        
        nombres_grupos = {g["nombre"] for g in grupos}
        grupos_interseccion = nombres_grupos.intersection(GRUPOS_PERMITIDOS)
        
        if not grupos_interseccion:
            raise Exception("El usuario no pertenece a los grupos de RRHH permitidos")
        
        grupo_del_usuario = next(iter(grupos_interseccion))
        
        dni = obtener_campo_usuario(user_id, "dni")
        limite_adelanto = obtener_campo_usuario(user_id, "limite_adelanto")
        legajo = obtener_campo_usuario(user_id, "legajo")
        
        usuario_detalle = {
            "id": usuario.get("id"),
            "nombre": usuario.get("firstName"),
            "apellido": usuario.get("lastName"),
            "email": usuario.get("email"),
            "grupo": grupo_del_usuario,
            "dni": dni,
            "limite_adelanto": limite_adelanto,
            "legajo": legajo
        }
        
        return usuario_detalle
    
    except httpx.HTTPError as e:
        raise Exception(f"Error al conectar con Keycloak: {str(e)}")
    except Exception as e:
        raise Exception(f"Error al obtener detalle del usuario: {str(e)}")
