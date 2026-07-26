from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db
from fastapi import APIRouter, Depends, HTTPException

router = APIRouter(prefix="/categorias", tags=["Categorías"])

@router.post("/", response_model=schemas.CategoriaRespuesta)
def crear_categoria(categoria: schemas.CategoriaCrear, db: Session = Depends(get_db)):
    nueva = models.Categoria(**categoria.model_dump())
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva

@router.get("/", response_model=list[schemas.CategoriaRespuesta])
def listar_categorias(db: Session = Depends(get_db)):
    return db.query(models.Categoria).all()

@router.put("/{categoria_id}", response_model=schemas.CategoriaRespuesta)
def actualizar_categoria(categoria_id: int, datos: schemas.CategoriaCrear, db: Session = Depends(get_db)):
    categoria = db.query(models.Categoria).filter(models.Categoria.id == categoria_id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    for campo, valor in datos.model_dump().items():
        setattr(categoria, campo, valor)
    db.commit()
    db.refresh(categoria)
    return categoria

@router.delete("/{categoria_id}")
def borrar_categoria(categoria_id: int, db: Session = Depends(get_db)):
    categoria = db.query(models.Categoria).filter(models.Categoria.id == categoria_id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    db.delete(categoria)
    db.commit()
    return {"mensaje": f"Categoría {categoria_id} eliminada"}