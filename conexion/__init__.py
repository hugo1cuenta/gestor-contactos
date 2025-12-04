from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

# instanciaas sin inicializar  se iniciara  en app.py con init_app
db = SQLAlchemy()
csrf = CSRFProtect()
