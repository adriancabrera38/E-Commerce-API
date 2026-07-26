from pydantic import BaseModel
from typing import Optional

class ProductoBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    precio: float
    sku: str
    categoria_id: int
    proveedor_id: Optional[int] = None

class ProductoCrear(ProductoBase):
    pass

class ProductoRespuesta(ProductoBase):
    id: int

    class Config:
        from_attributes = True

class CategoriaBase(BaseModel):
    nombre: str
    categoria_padre_id: Optional[int] = None

class CategoriaCrear(CategoriaBase):
    pass

class CategoriaRespuesta(CategoriaBase):
    id: int

    class Config:
        from_attributes = True


class ProveedorBase(BaseModel):
    nombre: str
    contacto: Optional[str] = None

class ProveedorCrear(ProveedorBase):
    pass

class ProveedorRespuesta(ProveedorBase):
    id: int

    class Config:
        from_attributes = True


from typing import List

class LineaPedidoCrear(BaseModel):
    producto_id: int
    cantidad: int

class PedidoCrear(BaseModel):
    usuario_id: int
    lineas: List[LineaPedidoCrear]

class LineaPedidoRespuesta(BaseModel):
    id: int
    producto_id: int
    cantidad: int
    precio_unitario: float

    class Config:
        from_attributes = True

class PedidoRespuesta(BaseModel):
    id: int
    usuario_id: int
    estado: str
    total: float
    lineas: List[LineaPedidoRespuesta]

    class Config:
        from_attributes = True

class UsuarioBase(BaseModel):
    nombre: str
    email: str

class UsuarioCrear(UsuarioBase):
    contrasena: str

class UsuarioRespuesta(UsuarioBase):
    id: int
    rol: str

    class Config:
        from_attributes = True