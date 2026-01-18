from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional

from .database import get_db
from . import crud, models, schemas
from .config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError:
        raise credentials_exception
    
    user = crud.get_user_by_username(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user

def get_current_active_user(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    if not current_user.activo:
        raise HTTPException(status_code=400, detail="Usuario inactivo")
    return current_user

def get_current_admin_user(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    if current_user.rol.nombre != "Administrador del Sistema":
        raise HTTPException(
            status_code=403, 
            detail="Permisos insuficientes. Se requiere rol de administrador."
        )
    return current_user

def get_current_medical_user(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    allowed_roles = ["Médico Ocupacional", "Especialista", "Administrador del Sistema"]
    if current_user.rol.nombre not in allowed_roles:
        raise HTTPException(
            status_code=403, 
            detail="Permisos insuficientes. Se requiere rol médico."
        )
    return current_user

def get_current_lab_user(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    allowed_roles = ["Personal de Laboratorio", "Administrador del Sistema"]
    if current_user.rol.nombre not in allowed_roles:
        raise HTTPException(
            status_code=403, 
            detail="Permisos insuficientes. Se requiere rol de laboratorio."
        )
    return current_user

def get_current_cashier_user(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    allowed_roles = ["Personal de Admisiones", "Administrador del Sistema", "Tesorería"]
    if current_user.rol.nombre not in allowed_roles:
        raise HTTPException(
            status_code=403, 
            detail="Permisos insuficientes. Se requiere rol de caja/tesorería."
        )
    return current_user