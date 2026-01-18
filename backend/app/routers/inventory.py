from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_cashier_user  # o get_current_admin_user si prefieres

router = APIRouter(
    prefix="/inventory",
    tags=["Inventario"],
)


@router.post("/products", response_model=schemas.InventoryProduct)
def create_product(
    product_in: schemas.InventoryProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_cashier_user),
):
    """
    Crear un nuevo producto de inventario.
    """
    # Verificar que no exista el código
    existing = (
        db.query(models.InventoryProduct)
        .filter(models.InventoryProduct.codigo == product_in.codigo)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Ya existe un producto con ese código",
        )

    db_product = models.InventoryProduct(
        categoria_id=product_in.categoria_id,
        codigo=product_in.codigo,
        nombre=product_in.nombre,
        descripcion=product_in.descripcion,
        unidad_medida=product_in.unidad_medida,
        stock_minimo=product_in.stock_minimo,
        stock_actual=0,
        precio_unitario=product_in.precio_unitario,
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.get("/products", response_model=List[schemas.InventoryProduct])
def list_products(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_cashier_user),
):
    """
    Listar todos los productos de inventario.
    """
    products = db.query(models.InventoryProduct).order_by(models.InventoryProduct.nombre).all()
    return products


@router.get("/products/low-stock", response_model=List[schemas.InventoryProduct])
def list_low_stock_products(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_cashier_user),
):
    """
    Listar productos con stock por debajo o igual al mínimo.
    """
    products = (
        db.query(models.InventoryProduct)
        .filter(models.InventoryProduct.stock_actual <= models.InventoryProduct.stock_minimo)
        .order_by(models.InventoryProduct.nombre)
        .all()
    )
    return products


@router.put("/products/{product_id}", response_model=schemas.InventoryProduct)
def update_product(
    product_id: int,
    product_in: schemas.InventoryProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_cashier_user),
):
    """
    Actualizar datos de un producto de inventario.
    (Usa InventoryProductCreate como cuerpo por simplicidad.)
    """
    db_product = (
        db.query(models.InventoryProduct)
        .filter(models.InventoryProduct.id == product_id)
        .first()
    )
    if not db_product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    db_product.categoria_id = product_in.categoria_id
    db_product.codigo = product_in.codigo
    db_product.nombre = product_in.nombre
    db_product.descripcion = product_in.descripcion
    db_product.unidad_medida = product_in.unidad_medida
    db_product.stock_minimo = product_in.stock_minimo
    db_product.precio_unitario = product_in.precio_unitario

    db.commit()
    db.refresh(db_product)
    return db_product
