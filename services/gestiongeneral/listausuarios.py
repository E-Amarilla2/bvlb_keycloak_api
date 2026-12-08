import httpx

from services.funcioneskeycloak.get_admin_base_url import get_admin_base_url
from services.funcioneskeycloak.get_admin_token import get_admin_token


async def listar_usuarios(filtro: str = None):
    """
    Obtiene la lista de usuarios de gestión general de Keycloak con filtro.
    """
    from services.gestiongeneral.detallesusuarios import obtener_lista_usuarios
    
    return await obtener_lista_usuarios(filtro)
