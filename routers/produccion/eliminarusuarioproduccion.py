from fastapi import APIRouter, HTTPException, Depends

from schemas.delete_user import DeleteUserRequest

from services.gestionproduccion.eliminarusuario import eliminar_usuario

from security.permissions import require_role


router = APIRouter(
    prefix="/usuarios-produccion",
    tags=["Produccion"]
)

@router.post(
    "/eliminar",
    dependencies=[Depends(require_role("PERMISO_CREAR_USUARIOS_PRODUCCION"))]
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