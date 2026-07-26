from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.post("/", response_model=schemas.PedidoRespuesta)
def crear_pedido(pedido: schemas.PedidoCrear, db: Session = Depends(get_db)):
    # 1. Comprobar que el usuario existe
    usuario = db.query(models.Usuario).filter(models.Usuario.id == pedido.usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    if not pedido.lineas:
        raise HTTPException(status_code=400, detail="El pedido debe tener al menos una línea")

    # 2. Validar stock disponible de cada producto ANTES de tocar nada
    productos_map = {}
    for linea in pedido.lineas:
        producto = db.query(models.Producto).filter(models.Producto.id == linea.producto_id).first()
        if not producto:
            raise HTTPException(status_code=404, detail=f"Producto {linea.producto_id} no encontrado")

        stock_actual = calcular_stock(db, producto.id)
        if stock_actual < linea.cantidad:
            raise HTTPException(
                status_code=400,
                detail=f"Stock insuficiente para '{producto.nombre}': disponible {stock_actual}, solicitado {linea.cantidad}"
            )
        productos_map[linea.producto_id] = producto

    # 3. Crear el pedido
    nuevo_pedido = models.Pedido(usuario_id=pedido.usuario_id, estado=models.EstadoPedido.pendiente, total=0.0)
    db.add(nuevo_pedido)
    db.flush()  # para obtener nuevo_pedido.id antes del commit final

    total = 0.0
    for linea in pedido.lineas:
        producto = productos_map[linea.producto_id]
        precio_actual = producto.precio  # se congela el precio en este momento

        nueva_linea = models.LineaPedido(
            pedido_id=nuevo_pedido.id,
            producto_id=producto.id,
            cantidad=linea.cantidad,
            precio_unitario=precio_actual,
        )
        db.add(nueva_linea)
        total += precio_actual * linea.cantidad

        # 4. Registrar la salida de stock
        movimiento = models.InventarioMovimiento(
            producto_id=producto.id,
            tipo=models.TipoMovimiento.salida,
            cantidad=linea.cantidad,
            motivo=f"Venta - pedido {nuevo_pedido.id}",
        )
        db.add(movimiento)

    nuevo_pedido.total = total
    db.commit()
    db.refresh(nuevo_pedido)
    return nuevo_pedido


@router.get("/", response_model=list[schemas.PedidoRespuesta])
def listar_pedidos(db: Session = Depends(get_db)):
    return db.query(models.Pedido).all()


@router.get("/{pedido_id}", response_model=schemas.PedidoRespuesta)
def obtener_pedido(pedido_id: int, db: Session = Depends(get_db)):
    pedido = db.query(models.Pedido).filter(models.Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return pedido


def calcular_stock(db: Session, producto_id: int) -> int:
    """Suma entradas y resta salidas para saber el stock actual real."""
    entradas = db.query(models.InventarioMovimiento).filter(
        models.InventarioMovimiento.producto_id == producto_id,
        models.InventarioMovimiento.tipo == models.TipoMovimiento.entrada
    ).all()
    salidas = db.query(models.InventarioMovimiento).filter(
        models.InventarioMovimiento.producto_id == producto_id,
        models.InventarioMovimiento.tipo == models.TipoMovimiento.salida
    ).all()
    total_entradas = sum(m.cantidad for m in entradas)
    total_salidas = sum(m.cantidad for m in salidas)
    return total_entradas - total_salidas