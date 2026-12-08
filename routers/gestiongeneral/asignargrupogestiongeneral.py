from fastapi import APIRouter, HTTPException, Depends

from schemas.usersgestiongeneral import AsignarGrupoGestionGeneralRequest

from services.gestiongeneral.asignargrupo import asignar_grupo

from security.permissions import require_role
from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user

router = APIRouter(
    prefix="/usuarios-gestion-general",
    tags=["Gestion General"]
)

@router.post(
    "/{user_id}/asignar-grupo",
    dependencies=[Depends(require_role("PERMISO_ASIGNAR_GRUPO_GESTION_GENERAL"))]
)
async def assign_group(
    user_id: str,
    data: AsignarGrupoGestionGeneralRequest
):

    try:
        resultado = await asignar_grupo(user_id, data.grupo)
        return resultado

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
