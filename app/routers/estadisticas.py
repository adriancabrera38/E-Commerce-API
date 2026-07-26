from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from ..database import get_db

router = APIRouter(prefix="/estadisticas", tags=["Estadísticas"])


@router.get("/productos-mas-vendidos")
def productos_mas_vendidos(limite: int = 5, db: Session = Depends(get_db)):
    """Top productos por unidades vendidas, sumando todas las líneas de pedido."""
    query = text("""
        SELECT
            p.id,
            p.nombre,
            SUM(lp.cantidad) AS unidades_vendidas,
            SUM(lp.cantidad * lp.precio_unitario) AS ingresos_generados
        FROM lineas_pedido lp
        JOIN productos p ON p.id = lp.producto_id
        GROUP BY p.id, p.nombre
        ORDER BY unidades_vendidas DESC
        LIMIT :limite
    """)
    resultado = db.execute(query, {"limite": limite})
    return [dict(fila._mapping) for fila in resultado]


@router.get("/stock-bajo")
def alertas_stock_bajo(umbral: int = 10, db: Session = Depends(get_db)):
    """Productos cuyo stock actual (entradas - salidas) está por debajo del umbral."""
    query = text("""
        SELECT
            p.id,
            p.nombre,
            COALESCE(SUM(CASE WHEN im.tipo = 'entrada' THEN im.cantidad ELSE 0 END), 0)
            - COALESCE(SUM(CASE WHEN im.tipo = 'salida' THEN im.cantidad ELSE 0 END), 0) AS stock_actual
        FROM productos p
        LEFT JOIN inventario_movimientos im ON im.producto_id = p.id
        GROUP BY p.id, p.nombre
        HAVING COALESCE(SUM(CASE WHEN im.tipo = 'entrada' THEN im.cantidad ELSE 0 END), 0)
             - COALESCE(SUM(CASE WHEN im.tipo = 'salida' THEN im.cantidad ELSE 0 END), 0) < :umbral
        ORDER BY stock_actual ASC
    """)
    resultado = db.execute(query, {"umbral": umbral})
    return [dict(fila._mapping) for fila in resultado]


@router.get("/clientes-top")
def clientes_con_mas_gasto(limite: int = 5, db: Session = Depends(get_db)):
    """Clientes ordenados por gasto acumulado en pedidos."""
    query = text("""
        SELECT
            u.id,
            u.nombre,
            u.email,
            COUNT(DISTINCT pe.id) AS numero_pedidos,
            SUM(pe.total) AS gasto_total
        FROM usuarios u
        JOIN pedidos pe ON pe.usuario_id = u.id
        GROUP BY u.id, u.nombre, u.email
        ORDER BY gasto_total DESC
        LIMIT :limite
    """)
    resultado = db.execute(query, {"limite": limite})
    return [dict(fila._mapping) for fila in resultado]


@router.get("/ingresos-por-mes")
def ingresos_por_mes(db: Session = Depends(get_db)):
    """Ingresos totales agrupados por mes, útil para ver tendencia de ventas."""
    query = text("""
        SELECT
            DATE_TRUNC('month', fecha) AS mes,
            SUM(total) AS ingresos,
            COUNT(*) AS numero_pedidos
        FROM pedidos
        GROUP BY DATE_TRUNC('month', fecha)
        ORDER BY mes DESC
    """)
    resultado = db.execute(query)
    return [dict(fila._mapping) for fila in resultado]