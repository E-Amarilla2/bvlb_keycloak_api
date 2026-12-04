from fastapi import APIRouter, HTTPException, Depends

from schemas.delete_user import DeleteUserRequest

from services.gestionrrhh.eliminarusuario import eliminar_usuario

from security.permissions import require_role


router = APIRouter(
    prefix="/usuarios-rrhh",
    tags=["RRHH"]
)

@router.post(
    "/eliminar",
    dependencies=[Depends(require_role("PERMISO_CREAR_USUARIOS_RRHH"))]
)
async def eliminar_usuario_grupos(
    data: DeleteUserRequest
):

    try:
        resultado = await eliminar_usuario(
            user_id=data.id
        )

        return resultado

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )