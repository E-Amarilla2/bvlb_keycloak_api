from fastapi import APIRouter, HTTPException, Depends, Query

from services.gestiongeneral.listausuarios import listar_usuarios

from security.permissions import require_role
from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user

router = APIRouter(
    prefix="/usuarios-gestion-general",
    tags=["Gestion General"]
)

@router.get(
    "/lista",
    dependencies=[Depends(require_role("PERMISO_LISTAR_USUARIOS_GESTION_GENERAL"))]
)
async def list_users(
    filtro: str = Query(None, description="Filtro por nombre o apellido")
):

    try:
        usuarios = await listar_usuarios(filtro)
        return usuarios

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
