import httpx
from sqlalchemy import text
from typing import Optional
import logging
from fastapi import UploadFile

from services.funcioneskeycloak.get_admin_base_url import get_admin_base_url
from services.funcioneskeycloak.get_admin_token import get_admin_token
from services.funcioneskeycloak.get_user import get_user

from services.funcioneskeycloak.verificar_conexiones import verificar_conexiones

from services.gestionpermisos.listagrupos import obtener_grupos_realm
from services.gestiongeneral.manejar_imagen import guardar_imagen
from config.db import SessionLocal
from models.usuarios import Usuarios
from core.config import settings

logger = logging.getLogger(__name__)

async def _asignar_grupo_a_usuario(user_id: str, grupo: str, token: str):
    """
    Asigna un grupo a un usuario en Keycloak.
    """
    try:
        logger.debug(f"Asignando grupo '{grupo}' al usuario {user_id}")
        headers = {
            "Authorization": f"Bearer {token}"
        }
        
        all_grupos_url = f"{get_admin_base_url()}/groups"
        async with httpx.AsyncClient() as client:
            all_grupos_response = await client.get(
                all_grupos_url,
                headers=headers
            )
            all_grupos_response.raise_for_status()
            
            all_grupos = all_grupos_response.json()
            
            grupo_encontrado = None
            for g in all_grupos:
                if g["name"] == grupo:
                    grupo_encontrado = g
                    break
            
            if not grupo_encontrado:
                logger.error(f"El grupo '{grupo}' no existe en Keycloak")
                raise Exception(f"El grupo '{grupo}' no existe en Keycloak")
        
        grupo_id = grupo_encontrado["id"]
        logger.debug(f"Grupo encontrado - Nombre: {grupo}, ID: {grupo_id}")
        
        grupos_url = f"{get_admin_base_url()}/users/{user_id}/groups/{grupo_id}"
        async with httpx.AsyncClient() as client:
            join_response = await client.put(
                grupos_url,
                headers=headers
            )
            join_response.raise_for_status()
        
        logger.info(f"Grupo asignado exitosamente - Usuario: {user_id}, Grupo: {grupo}")
    
    except Exception as e:
        logger.error(f"Error al asignar grupo - Usuario: {user_id}, Grupo: {grupo}, Error: {str(e)}", exc_info=True)
        raise Exception(f"Error al asignar grupo: {str(e)}")

async def crear_usuario(
    username: str,
    email: str,
    first_name: str,
    last_name: str,
    password: str,
    habilitado: bool = True,
    dni: int | None = None,
    legajo: int | None = None,
    grupo: Optional[str] = None,
    archivo_imagen: Optional[UploadFile] = None
):
    """
    Crea un usuario en Keycloak y luego en MySQL.
    Verifica conexiones antes de crear.
    """
    
    await verificar_conexiones()

    GRUPOS_PERMITIDOS = {"GRUPO_BOMBEROS_GESTION"}
    if grupo is not None:
        if grupo not in GRUPOS_PERMITIDOS:
            raise Exception(f"El grupo '{grupo}' no es permitido. Solo se permiten: {', '.join(GRUPOS_PERMITIDOS)}")
        
    db = SessionLocal()
    try:
        logger.debug(f"Consultando base de datos - DNI: {dni}, Legajo: {legajo}")
        query = db.query(Usuarios)
        
        if dni is not None and legajo is not None:
            logger.debug(f"Búsqueda por DNI y Legajo")
            usuario_existente = query.filter(
                (Usuarios.dni == dni) | (Usuarios.legajo == legajo)
            ).first()
        elif dni is not None:
            logger.debug(f"Búsqueda por DNI: {dni}")
            usuario_existente = query.filter(Usuarios.dni == dni).first()
        else:
            logger.debug(f"Búsqueda por Legajo: {legajo}")
            usuario_existente = query.filter(Usuarios.legajo == legajo).first()
        
        db.close()
        
        if usuario_existente:
            logger.info(f"Usuario existente encontrado en BD - ID: {usuario_existente.id}, DNI: {usuario_existente.dni}, Legajo: {usuario_existente.legajo}")
            
            logger.warning(f"Usuario existente - Code: EXISTE_GENERAL")
            return {
                "success": False,
                "code": "EXISTE_GENERAL",
                "detail": f"El DNI o LEGAJO ingresado ya se encuentra asignado a un usuario perteneciente al sistema.",
                "id": usuario_existente.id
            }
    except Exception as e:
        logger.error(f"Error verificando usuarios existentes - DNI: {dni}, Legajo: {legajo}, Error: {str(e)}", exc_info=True)
        db.close()
        raise Exception(f"Error verificando usuarios existentes: {str(e)}")
    
    try:
        token = await get_admin_token()

        url = (
            f"{get_admin_base_url()}"
            "/users"
        )
        
        logger.debug(f"Verificando si el email ya existe en Keycloak: {email}")
        
        # Verificar si el email ya existe EN KEYCLOAK
        async with httpx.AsyncClient() as client:
            check_email_response = await client.get(
                f"{url}?email={email}",
                headers={
                    "Authorization": f"Bearer {token}"
                }
            )
            check_email_response.raise_for_status()
            
            usuarios_con_email = check_email_response.json()
            
            if usuarios_con_email:
                logger.warning(f"Email duplicado encontrado en Keycloak - Email: {email}, Usuarios encontrados: {len(usuarios_con_email)}")
                return {
                    "success": False,
                    "code": "EMAIL_DUPLICADO",
                    "detail": f"El email '{email}' ya se encuentra registrado en el sistema."
                }
        
        logger.debug(f"Email disponible. Procediendo a crear usuario en Keycloak")
        
        body = {
            "username": username,
            "email": email,
            "firstName": first_name,
            "lastName": last_name,
            "enabled": habilitado,
            "emailVerified": False,
            "requiredActions": [
                "UPDATE_PASSWORD"
            ],
            "credentials": [
                {
                    "type": "password",
                    "value": password,
                    "temporary": True
                }
            ]
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                json=body,
                headers={
                    "Authorization": f"Bearer {token}"
                }
            )

            response.raise_for_status()

            location = response.headers["Location"]

        user_id = location.split("/")[-1]
        logger.info(f"Usuario creado en Keycloak - ID: {user_id}, Email: {email}")
        
        try:
            logger.debug(f"Asignando grupo automático 'GRUPO_BOMBEROS_GESTION' al usuario {user_id}")
            await _asignar_grupo_a_usuario(user_id, "GRUPO_BOMBEROS_GESTION", token)
        except Exception as e:
            logger.error(f"Error al asignar grupo automático 'GRUPO_BOMBEROS_GESTION' - Usuario: {user_id}, Error: {str(e)}", exc_info=True)
            raise Exception(f"Error al asignar grupo automático: {str(e)}")
    
    except Exception as e:
        logger.error(f"Error al crear usuario en Keycloak - Email: {email}, Error: {str(e)}", exc_info=True)
        raise Exception(f"Falla en creación general: {str(e)}")
    
    if grupo is not None:
        try:
            logger.debug(f"Asignando grupo especificado '{grupo}' al usuario {user_id}")
            token = await get_admin_token()
            await _asignar_grupo_a_usuario(user_id, grupo, token)
        
        except Exception as e:
            logger.error(f"Error al asignar grupo - Usuario: {user_id}, Grupo: {grupo}, Error: {str(e)}", exc_info=True)
            raise Exception(f"Error al asignar grupo: {str(e)}")
    
    nombre_archivo_imagen = None
    if archivo_imagen is not None:
        try:
            logger.debug(f"Guardando imagen para usuario {user_id}")
            nombre_archivo_imagen = await guardar_imagen(archivo_imagen, user_id)
            logger.info(f"Imagen guardada exitosamente - Usuario: {user_id}, Archivo: {nombre_archivo_imagen}")
        except Exception as e:
            logger.error(f"Error al guardar imagen - Usuario: {user_id}, Error: {str(e)}", exc_info=True)
            raise Exception(f"Error al guardar imagen: {str(e)}")
    
    if dni is not None and legajo is not None:
        db = SessionLocal()
        try:
            logger.debug(f"Guardando datos en BD - User ID: {user_id}, DNI: {dni}, Legajo: {legajo}, Imagen: {nombre_archivo_imagen}")
            nuevo_usuario = Usuarios(
                id=user_id,
                dni=dni,
                legajo=legajo,
                nombre_archivo=nombre_archivo_imagen
            )
            
            db.add(nuevo_usuario)
            db.commit()
            db.close()
            
            logger.info(f"Usuario guardado en BD - ID: {user_id}, DNI: {dni}, Legajo: {legajo}, Imagen: {nombre_archivo_imagen}")
            
        except Exception as db_error:
            db.close()
            logger.error(f"Error al guardar usuario en BD - User ID: {user_id}, DNI: {dni}, Legajo: {legajo}, Error: {str(db_error)}", exc_info=True)
            raise Exception(f"Falla en creación en base de datos: {str(db_error)}")
    
    logger.info(f"Usuario creado exitosamente - ID: {user_id}, Email: {email}, DNI: {dni}, Legajo: {legajo}")

    return {
        "success": True,
        "detail": "Creación correcta",
        "user_id": user_id,
        "nombre": first_name,
        "apellido": last_name
    }
