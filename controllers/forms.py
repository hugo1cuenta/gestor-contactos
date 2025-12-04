from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, Length, Optional, EqualTo, ValidationError
from models.user import User


class ContactForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    telefono = StringField('Teléfono', validators=[Optional(), Length(max=30)])
    correo = StringField('Correo', validators=[Optional(), Email(), Length(max=150)])
    submit = SubmitField('Guardar')


class LoginForm(FlaskForm):
    username_or_email = StringField('Usuario o Correo', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Iniciar Sesión')


class RegisterForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Correo', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    password_confirm = PasswordField('Confirmar Contraseña', 
                                    validators=[DataRequired(), EqualTo('password', message='Las contraseñas no coinciden')])
    submit = SubmitField('Registrarse')
    
    def validate_username(self, field):
        """Verifica que el nombre de usuario sea único"""
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Este nombre de usuario ya existe.')
    
    def validate_email(self, field):
        """Verifica que el correo sea único"""
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('Este correo ya está registrado.')

class AdminEditForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Correo', validators=[DataRequired(), Email()])
    password = PasswordField('Nueva Contraseña', validators=[Optional(), Length(min=6)])
    is_admin = BooleanField('Es administrador')
    submit = SubmitField('Guardar Cambios')

