from app.database import engine
from sqlalchemy import text

try:
    with engine.connect() as conexion:
        resultado = conexion.execute(text("SELECT 1"))
        print("✅ Conexión exitosa:", resultado.fetchone())
except Exception as e:
    print("❌ Error de conexión:", e)