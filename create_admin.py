#!/usr/bin/env python
"""
Script para crear el usuario administrador por defecto.
Usuario: admin
Contraseña: admin123
"""

from app import create_app
from conexion import db
from models.user import User

app = create_app()

with app.app_context():
    # Verificar si el admin ya existe
    admin = User.query.filter_by(username='admin').first()
    if admin:
        print("✓ El usuario admin ya existe.")
    else:
        # Crear admin
        admin = User(
            username='admin',
            email='admin@gestor-contactos.local',
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("✓ Usuario administrador creado exitosamente.")
        print("  Usuario: admin")
        print("  Contraseña: admin123")
        print("  Correo: admin@gestor-contactos.local")
