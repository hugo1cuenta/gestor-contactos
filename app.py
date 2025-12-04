

from flask import Flask
from flask_login import LoginManager
from config import Config

# importar objetos compartidos y modulitos
from conexion import db, csrf
import controllers.main as main_controller
from models.user import User


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # inicializar extensiones
    db.init_app(app)
    csrf.init_app(app)

    # inicializar Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Por favor inicia sesión para acceder.'
    
    @login_manager.user_loader
    def load_user(user_id):
        """Cargar usuario por ID para sesiones"""
        return User.query.get(int(user_id))

    # registrar las rutas
    main_controller.init_app(app)

    # crear tablas si falta (requiere que la BD exista)
    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    import os

    app = create_app()
    # Permitir seleccionar puerto vía variable de entorno PORT (por defecto 5000)
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '127.0.0.1')
    app.run(host=host, port=port, debug=True)
 

