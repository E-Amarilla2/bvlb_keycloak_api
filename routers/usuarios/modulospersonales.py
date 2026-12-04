from fastapi import APIRouter, Depends

from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user
from services.gestionpersonal.modulospersonales import obtener_modulos_usuario

router = APIRouter(
    prefix="/modulos-personales",
    tags=["Permisos"]
)

@router.get("/lista")
async def get_modulos_personales(
    usuario: AuthenticatedUser = Depends(get_current_user)
):
    """
    Obtiene los módulos asignados al usuario.
    """
    modulos = await obtener_modulos_usuario(usuario.roles)
    return modulos