from fastapi import APIRouter, HTTPException, Depends

from services.gestiongeneral.detallesusuarios import obtener_detalle_usuario

from security.permissions import require_role
from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user

router = APIRouter(
    prefix="/usuarios-gestion-general",
    tags=["Gestion General"]
)

@router.get(
    "/{user_id}/detalle",
    dependencies=[Depends(require_role("PERMISO_DETALLAR_USUARIOS_GESTION_GENERAL"))]
)
async def get_user_details(
    user_id: str
):

    try:
        detalle = await obtener_detalle_usuario(user_id)
        return detalle

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
