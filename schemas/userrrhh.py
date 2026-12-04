from pydantic import BaseModel, EmailStr
from typing import Optional


class CreateUserRRHHRequest(BaseModel):

    email: EmailStr

    nombre: str

    apellido: str

    password: str

    dni: int | None = None

    legajo: int | None = None

    grupo: Optional[str] = None

    limite_adelanto: int | None = None