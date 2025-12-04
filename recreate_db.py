#!/usr/bin/env python
"""
Script para recrear todas las tablas de la base de datos.
Esto asegura que la columna user_id se agregue a la tabla contactos.
"""

from app import create_app
from conexion import db

app = create_app()

with app.app_context():
    print("Eliminando todas las tablas...")
    db.drop_all()
    print("✓ Tablas eliminadas.")
    
    print("Creando todas las tablas...")
    db.create_all()
    print("✓ Tablas creadas exitosamente.")
    print("\nTablas creadas:")
    print("  - users (tabla de usuarios)")
    print("  - contactos (tabla de contactos con user_id)")
