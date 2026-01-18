
# backend/create_initial_users.py

from app.database import SessionLocal, Base, engine
from app import models, security

def get_or_create_role(db, name: str, descripcion: str = ""):
    role = db.query(models.Role).filter(models.Role.nombre == name).first()
    if not role:
        role = models.Role(nombre=name, descripcion=descripcion)
        db.add(role)
        db.commit()
        db.refresh(role)
        print(f"✅ Rol creado: {name}")
    else:
        print(f"ℹ️ Rol ya existe: {name}")
    return role

def get_or_create_user(
    db,
    username: str,
    password: str,
    email: str,
    rol: models.Role,
    nombre: str,
    apellido: str,
):
    user = db.query(models.User).filter(models.User.username == username).first()
    if user:
        print(f"ℹ️ Usuario ya existe: {username}")
        return user

    hashed = security.get_password_hash(password)
    user = models.User(
        username=username,
        email=email,
        password_hash=hashed,
        nombre=nombre,
        apellido=apellido,
        dni="00000000",
        telefono="",
        rol_id=rol.id,
        activo=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"✅ Usuario creado: {username}")
    return user


def main():
    print("🚀 Creando usuarios iniciales...")

    # Asegurar que las tablas existen
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # 1. Crear roles con NOMBRES EXACTOS que usan las dependencias
        admin_role = get_or_create_role(
            db,
            "Administrador del Sistema",
            "Acceso completo a todos los módulos",
        )
        medico_role = get_or_create_role(
            db,
            "Médico Ocupacional",
            "Acceso a historia clínica y conceptos de aptitud",
        )
        admisiones_role = get_or_create_role(
            db,
            "Personal de Admisiones",
            "Registro de pacientes y admisiones",
        )
        lab_role = get_or_create_role(
            db,
            "Personal de Laboratorio",
            "Gestión de muestras y resultados",
        )

        # 2. Crear usuarios de prueba
        get_or_create_user(
            db,
            username="admin",
            password="admin123",
            email="admin@clinica.com",
            rol=admin_role,
            nombre="Juan",
            apellido="Pérez",
        )

        get_or_create_user(
            db,
            username="medico1",
            password="medico123",
            email="medico1@clinica.com",
            rol=medico_role,
            nombre="Carlos",
            apellido="García",
        )

        get_or_create_user(
            db,
            username="admisiones1",
            password="admisiones123",
            email="admisiones1@clinica.com",
            rol=admisiones_role,
            nombre="Ana",
            apellido="López",
        )

        get_or_create_user(
            db,
            username="lab1",
            password="lab123",
            email="lab1@clinica.com",
            rol=lab_role,
            nombre="Luis",
            apellido="Martínez",
        )

        print("✨ Usuarios iniciales listos.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
