from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
from sqlalchemy import Boolean
import enum

class RolUsuario(str, enum.Enum):
    cliente = "cliente"
    admin = "admin"

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    hash_contrasena = Column(String, nullable=False)
    rol = Column(Enum(RolUsuario), default=RolUsuario.cliente)
    fecha_registro = Column(DateTime(timezone=True), server_default=func.now())

    pedidos = relationship("Pedido", back_populates="usuario")


class Categoria(Base):
    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    categoria_padre_id = Column(Integer, ForeignKey("categorias.id"), nullable=True)

    productos = relationship("Producto", back_populates="categoria")


class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    descripcion = Column(String, nullable=True)
    precio = Column(Float, nullable=False)
    sku = Column(String, unique=True, index=True)
    categoria_id = Column(Integer, ForeignKey("categorias.id"))
    proveedor_id = Column(Integer, ForeignKey("proveedores.id"), nullable=True)

    categoria = relationship("Categoria", back_populates="productos")
    proveedor = relationship("Proveedor", back_populates="productos")


class Proveedor(Base):
    __tablename__ = "proveedores"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    contacto = Column(String, nullable=True)

    productos = relationship("Producto", back_populates="proveedor")


class EstadoPedido(str, enum.Enum):
    pendiente = "pendiente"
    pagado = "pagado"
    enviado = "enviado"
    cancelado = "cancelado"


class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    estado = Column(Enum(EstadoPedido), default=EstadoPedido.pendiente)
    total = Column(Float, default=0.0)

    usuario = relationship("Usuario", back_populates="pedidos")
    lineas = relationship("LineaPedido", back_populates="pedido")
    pago = relationship("Pago", back_populates="pedido", uselist=False)


class LineaPedido(Base):
    __tablename__ = "lineas_pedido"

    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    producto_id = Column(Integer, ForeignKey("productos.id"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Float, nullable=False)  # precio en el momento de la compra

    pedido = relationship("Pedido", back_populates="lineas")
    producto = relationship("Producto")


class TipoMovimiento(str, enum.Enum):
    entrada = "entrada"
    salida = "salida"


class InventarioMovimiento(Base):
    __tablename__ = "inventario_movimientos"

    id = Column(Integer, primary_key=True, index=True)
    producto_id = Column(Integer, ForeignKey("productos.id"), nullable=False)
    tipo = Column(Enum(TipoMovimiento), nullable=False)
    cantidad = Column(Integer, nullable=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    motivo = Column(String, nullable=True)

    producto = relationship("Producto")


class MetodoPago(str, enum.Enum):
    tarjeta = "tarjeta"
    paypal = "paypal"
    transferencia = "transferencia"


class Pago(Base):
    __tablename__ = "pagos"

    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), unique=True, nullable=False)
    metodo = Column(Enum(MetodoPago), nullable=False)
    importe = Column(Float, nullable=False)
    estado = Column(String, default="pendiente")
    fecha = Column(DateTime(timezone=True), server_default=func.now())

    pedido = relationship("Pedido", back_populates="pago")