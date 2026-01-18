from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session

from .. import crud, schemas, security, models
from ..database import get_db
from ..config import settings
from ..dependencies import get_current_active_user

router = APIRouter()


@router.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Endpoint de login que recibe username y password como form-data
    y devuelve un access_token JWT.
    """

    # Buscar usuario por username
    user = crud.get_user_by_username(db, username=username)
    if not user or not security.verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verificar que el usuario esté activo
    if not user.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario inactivo",
        )

    # Tiempo de expiración del token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # Rol en texto (si existe relación con Role)
    rol_nombre = user.rol.nombre if user.rol else None

    # Crear JWT
    access_token = security.create_access_token(
        data={"sub": user.username, "rol": rol_nombre},
        expires_delta=access_token_expires,
    )

    # Actualizar último login
    user.ultimo_login = datetime.utcnow()
    db.commit()

    # La respuesta cumple con schemas.Token
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.User)
async def read_users_me(
    current_user: models.User = Depends(get_current_active_user),
):
    """
    Devuelve los datos del usuario autenticado.
    """
    return current_user
