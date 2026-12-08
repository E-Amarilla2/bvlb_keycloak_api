from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from typing import Optional

from schemas.usersgestiongeneral import CreateUserGestionGeneralRequest

from services.funcioneskeycloak.get_user import get_user

from services.gestiongeneral.crearusuario import crear_usuario

from security.permissions import require_role
from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user

router = APIRouter(
    prefix="/usuarios-gestion-general",
    tags=["Gestion General"]
)

@router.post(
    "/crear",
    dependencies=[Depends(require_role("PERMISO_CREAR_USUARIOS_GESTION_GENERAL"))]
)
async def create_new_user(
    email: str = Form(...),
    nombre: str = Form(...),
    apellido: str = Form(...),
    dni: Optional[int] = Form(None),
    legajo: Optional[int] = Form(None),
    grupo: Optional[str] = Form(None),
    archivo_imagen: Optional[UploadFile] = File(None)
):

    try:
        resultado = await crear_usuario(
            username=email,
            email=email,
            first_name=nombre,
            last_name=apellido,
            password="12345678",
            habilitado=True,
            dni=dni,
            legajo=legajo,
            grupo=grupo,
            archivo_imagen=archivo_imagen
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
