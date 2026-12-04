from pydantic import BaseModel
from typing import Optional


class CreatePermisoRequest(BaseModel):
    
    nombre: str
    
    descripcion: Optional[str] = None
