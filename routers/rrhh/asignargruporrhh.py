from fastapi import APIRouter, HTTPException, Depends

from schemas.asignar_grupo import AssignGroupRequest

from services.gestionrrhh.asignargrupo import asignar_grupo

from security.permissions import require_role

router = APIRouter(
    prefix="/usuarios-rrhh",
    tags=["RRHH"]
)

@router.post(
    "/asignar-grupo",
    dependencies=[Depends(require_role("PERMISO_CREAR_USUARIOS_RRHH"))]
)
async def assign_group_to_user(
    data: AssignGroupRequest
):

    try:
        resultado = await asignar_grupo(
            user_id=data.id,
            grupo=data.grupo
        )

        return resultado

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )