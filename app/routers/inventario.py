from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db
from .pedidos import calcular_stock

router = APIRouter(prefix="/inventario", tags=["Inventario"])


@router.post("/entrada")
def registrar_entrada(producto_id: int, cantidad: int, motivo: str = "Reposición de stock", db: Session = Depends(get_db)):
    producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    movimiento = models.InventarioMovimiento(
        producto_id=producto_id,
        tipo=models.TipoMovimiento.entrada,
        cantidad=cantidad,
        motivo=motivo,
    )
    db.add(movimiento)
    db.commit()

    stock_actual = calcular_stock(db, producto_id)
    return {"mensaje": f"Entrada registrada para '{producto.nombre}'", "stock_actual": stock_actual}


@router.get("/stock/{producto_id}")
def ver_stock(producto_id: int, db: Session = Depends(get_db)):
    producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"producto": producto.nombre, "stock_actual": calcular_stock(db, producto_id)}