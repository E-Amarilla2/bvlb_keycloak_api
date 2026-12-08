from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from typing import Optional

from schemas.usersgestiongeneral import EditUserGestionGeneralRequest

from services.gestiongeneral.editarusuario import editar_usuario

from security.permissions import require_role
from schemas.authenticated_user import AuthenticatedUser
from security.dependencies import get_current_user

router = APIRouter(
    prefix="/usuarios-gestion-general",
    tags=["Gestion General"]
)

@router.put(
    "/{user_id}/editar",
    dependencies=[Depends(require_role("PERMISO_EDITAR_USUARIOS_GESTION_GENERAL"))]
)
async def edit_user(
    user_id: str,
    email: Optional[str] = Form(None),
    nombre: Optional[str] = Form(None),
    apellido: Optional[str] = Form(None),
    dni: Optional[int] = Form(None),
    legajo: Optional[int] = Form(None),
    grupo: Optional[str] = Form(None),
    archivo_imagen: Optional[UploadFile] = File(None)
):

    try:
        resultado = await editar_usuario(
            user_id=user_id,
            email=email,
            nombre=nombre,
            apellido=apellido,
            legajo=legajo,
            dni=dni,
            grupo=grupo,
            archivo_imagen=archivo_imagen
        )

        return resultado

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
