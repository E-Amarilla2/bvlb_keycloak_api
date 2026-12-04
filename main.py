from fastapi import FastAPI, Depends

from core.config import settings

from routers.usuarios import detalles
from routers.usuarios import usuarios
from routers.usuarios import estadousuarios
from routers.usuarios import reestablecercontraseña
from routers.usuarios import gestionpersonal
from routers.usuarios import listausuarios
from routers.usuarios import detalleusuario
from routers.usuarios import editarusuario
from routers.usuarios import eliminarusuario
from routers.usuarios import modulospersonales
from routers.usuarios import submodulospersonales


from routers.permisos import listagrupos
from routers.permisos import listamodulos
from routers.permisos import listasubmodulos
from routers.permisos import listapermisos
from routers.permisos import crearmodulos
from routers.permisos import crearsubmodulos
from routers.permisos import crearpermiso
from routers.permisos import editarmodulos
from routers.permisos import editarsubmodulos
from routers.permisos import editarpermisos
from routers.permisos import creargrupos
from routers.permisos import editargrupos
from routers.permisos import estadomodulos
from routers.permisos import estadosubmodulos
from routers.permisos import detallegrupos
from routers.permisos import detallemodulos
from routers.permisos import detallesubmodulos
from routers.permisos import detallepermisos
from routers.permisos import eliminargrupos
from routers.permisos import eliminarmodulos
from routers.permisos import eliminarsubmodulos
from routers.permisos import eliminarpermisos

from routers.produccion import detallesusuariosproduccion
from routers.produccion import crearusuarioproduccion
from routers.produccion import listausuariosproduccion
from routers.produccion import editarusuarioproduccion
from routers.produccion import asignargrupoproduccion
from routers.produccion import eliminarusuarioproduccion

from routers.rrhh import asignargruporrhh
from routers.rrhh import crearusuariorrhh
from routers.rrhh import detallesusuariosrrhh
from routers.rrhh import editarusuariorrhh
from routers.rrhh import eliminarusuariorrhh
from routers.rrhh import listausuariosrrhh

from sqlalchemy import create_engine, text 
from urllib.parse import quote_plus
from config import db
from config.sql_loader import cargar_datos_iniciales

import os
from dotenv import load_dotenv

from models.usuarios import Usuarios
from models.modulos import Modulos
from models.submodulos import Submodulos

load_dotenv()

with create_engine(
    f"mysql+pymysql://{os.getenv('DB_USER')}:{quote_plus(os.getenv('DB_PASSWORD', ''))}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}"
).connect() as connection:
    connection.execute(text(f"CREATE DATABASE IF NOT EXISTS {os.getenv('DB_NAME')}"))
    print(f"✓ Base de datos '{os.getenv('DB_NAME')}' verificada o creada exitosamente")

db.Base.metadata.drop_all(bind=db.engine)
db.Base.metadata.create_all(bind=db.engine)
#cargar_datos_iniciales()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    disable_telemetry=True
)

app.include_router(detalles.router)
app.include_router(gestionpersonal.router)


app.include_router(detallesusuariosproduccion.router)
app.include_router(listausuariosproduccion.router)
app.include_router(crearusuarioproduccion.router)
app.include_router(asignargrupoproduccion.router)
app.include_router(eliminarusuarioproduccion.router)
app.include_router(editarusuarioproduccion.router)


app.include_router(detallesusuariosrrhh.router)
app.include_router(listausuariosrrhh.router)
app.include_router(crearusuariorrhh.router)
app.include_router(asignargruporrhh.router)
app.include_router(eliminarusuariorrhh.router)
app.include_router(editarusuariorrhh.router)


app.include_router(usuarios.router)
app.include_router(estadousuarios.router)
app.include_router(editarusuario.router)
app.include_router(reestablecercontraseña.router)
app.include_router(listausuarios.router)
app.include_router(detalleusuario.router)
app.include_router(eliminarusuario.router)


app.include_router(modulospersonales.router)
app.include_router(submodulospersonales.router)
app.include_router(listagrupos.router)
app.include_router(listamodulos.router)
app.include_router(listasubmodulos.router)
app.include_router(listapermisos.router)
app.include_router(detallegrupos.router)
app.include_router(detallemodulos.router)
app.include_router(detallesubmodulos.router)
app.include_router(detallepermisos.router)
app.include_router(creargrupos.router)
app.include_router(crearmodulos.router)
app.include_router(crearsubmodulos.router)
app.include_router(crearpermiso.router)
app.include_router(editargrupos.router)
app.include_router(editarmodulos.router)
app.include_router(editarsubmodulos.router)
app.include_router(editarpermisos.router)
app.include_router(estadomodulos.router)
app.include_router(estadosubmodulos.router)
app.include_router(eliminargrupos.router)
app.include_router(eliminarmodulos.router)
app.include_router(eliminarsubmodulos.router)
app.include_router(eliminarpermisos.router)