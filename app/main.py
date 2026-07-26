from fastapi import FastAPI
from .database import engine, Base
from .routers import productos, categorias, proveedores, pedidos, inventario, usuarios, estadisticas

app = FastAPI(title="E-Commerce API")

app.include_router(productos.router)
app.include_router(categorias.router)
app.include_router(proveedores.router)
app.include_router(pedidos.router)
app.include_router(inventario.router)
app.include_router(usuarios.router)
app.include_router(estadisticas.router)

@app.get("/")
def read_root():
    return {"mensaje": "API de E-Commerce funcionando"}