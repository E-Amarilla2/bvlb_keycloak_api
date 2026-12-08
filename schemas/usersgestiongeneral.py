from pydantic import BaseModel, EmailStr
from typing import Optional
from fastapi import UploadFile


class CreateUserGestionGeneralRequest(BaseModel):

    email: EmailStr

    nombre: str

    apellido: str

    dni: int | None = None

    legajo: int | None = None

    grupo: Optional[str] = None


class EditUserGestionGeneralRequest(BaseModel):

    email: Optional[EmailStr] = None

    nombre: Optional[str] = None

    apellido: Optional[str] = None

    dni: Optional[int] = None

    legajo: Optional[int] = None

    grupo: Optional[str] = None


class AsignarGrupoGestionGeneralRequest(BaseModel):

    grupo: str
