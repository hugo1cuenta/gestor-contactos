from conexion import db


class Contact(db.Model):
    __tablename__ = 'contactos'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    telefono = db.Column(db.String(30))
    correo = db.Column(db.String(150))
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    # Clave foránea: cada contacto pertenece a un usuario
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
