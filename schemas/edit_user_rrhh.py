from pydantic import BaseModel
from typing import Optional

class UpdateUserRequestRRHH(BaseModel):

    email: Optional[str] = None

    nombre: Optional[str] = None

    apellido: Optional[str] = None
    
    legajo: Optional[int] = None
    
    dni: Optional[int] = None

    limite_adelanto: Optional[int] = None
    
    grupo: Optional[str] = None