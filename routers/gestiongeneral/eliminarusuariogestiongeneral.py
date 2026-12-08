from fastapi import APIRouter, HTTPException, Depends

from services.gestiongeneral.eliminarusuario import eliminar_usuario

from security.permissions import require_role
from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user

router = APIRouter(
    prefix="/usuarios-gestion-general",
    tags=["Gestion General"]
)

@router.delete(
    "/{user_id}/eliminar",
    dependencies=[Depends(require_role("PERMISO_ELIMINAR_USUARIOS_GESTION_GENERAL"))]
)
async def delete_user(
    user_id: str
):

    try:
        resultado = await eliminar_usuario(user_id)
        return resultado

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
