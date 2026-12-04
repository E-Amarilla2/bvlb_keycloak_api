from fastapi import APIRouter, HTTPException, Depends

from schemas.userrrhh import CreateUserRRHHRequest

from services.funcioneskeycloak.get_user import get_user

from services.gestionrrhh.crearusuario import crear_usuario

from security.permissions import require_role
from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user

router = APIRouter(
    prefix="/usuarios-rrhh",
    tags=["RRHH"]
)

@router.post(
    "/crear",
    dependencies=[Depends(require_role("PERMISO_CREAR_USUARIOS_RRHH"))]
)
async def create_new_user(
    data: CreateUserRRHHRequest
):

    try:
        resultado = await crear_usuario(
            username=data.email,
            email=data.email,
            first_name=data.nombre,
            last_name=data.apellido,
            password=data.password,
            habilitado=True,
            dni=data.dni,
            legajo=data.legajo,
            grupo=data.grupo,
            limite_adelanto=data.limite_adelanto
        )

        return resultado

    except Exception as e:
        error_str = str(e)
        
        if "Falla en creación general" in error_str:
            raise HTTPException(
                status_code=400,
                detail=error_str
            )
        elif "Falla en creación en base de datos" in error_str:
            raise HTTPException(
                status_code=400,
                detail=error_str
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=str(e)
            )