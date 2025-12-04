from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, login_user, logout_user, current_user
from conexion import db
from models.contact import Contact
from models.user import User
from controllers.forms import ContactForm, LoginForm, RegisterForm, AdminEditForm
import sqlalchemy


# ===== RUTAS DE CONTACTOS (PROTEGIDAS) =====

@login_required
def index():
    """Mostrar contactos del usuario autenticado"""
    q = request.args.get('q', '').strip()
    if q:
        like = f"%{q}%"
        contactos = Contact.query.filter_by(user_id=current_user.id).filter(
            sqlalchemy.or_(Contact.nombre.ilike(like), Contact.telefono.ilike(like))
        ).order_by(Contact.nombre).all()
    else:
        contactos = Contact.query.filter_by(user_id=current_user.id).order_by(Contact.nombre).all()
    return render_template('index.html', contactos=contactos, q=q)


@login_required
def create():
    """Crear nuevo contacto para el usuario autenticado"""
    form = ContactForm()
    if form.validate_on_submit():
        c = Contact(
            nombre=form.nombre.data.strip(),
            telefono=form.telefono.data.strip(),
            correo=form.correo.data.strip(),
            user_id=current_user.id  # Asignar contacto al usuario actual
        )
        db.session.add(c)
        db.session.commit()
        flash('Contacto agregado correctamente.', 'exito')
        return redirect(url_for('index'))
    return render_template('crear.html', form=form)


@login_required
def edit(contact_id):
    """Editar contacto solo si pertenece al usuario autenticado"""
    contacto = Contact.query.get_or_404(contact_id)
    
    # Verificar que el contacto pertenece al usuario actual
    if contacto.user_id != current_user.id:
        flash('No tienes permiso para editar este contacto.', 'error')
        return redirect(url_for('index'))
    
    form = ContactForm(obj=contacto)
    if form.validate_on_submit():
        contacto.nombre = form.nombre.data.strip()
        contacto.telefono = form.telefono.data.strip()
        contacto.correo = form.correo.data.strip()
        db.session.commit()
        flash('Contacto actualizado.', 'exito')
        return redirect(url_for('index'))
    return render_template('editar.html', form=form, contacto=contacto)


@login_required
def delete(contact_id):
    """Eliminar contacto solo si pertenece al usuario autenticado"""
    contacto = Contact.query.get_or_404(contact_id)
    
    # Verificar que el contacto pertenece al usuario actual
    if contacto.user_id != current_user.id:
        flash('No tienes permiso para eliminar este contacto.', 'error')
        return redirect(url_for('index'))
    
    db.session.delete(contacto)
    db.session.commit()
    flash('Contacto eliminado.', 'advertencia')
    return redirect(url_for('index'))


# ===== RUTAS DE AUTENTICACIÓN =====

def login():
    """Iniciar sesión con usuario o correo"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Buscar por usuario o correo
        user = User.query.filter(
            sqlalchemy.or_(
                User.username == form.username_or_email.data,
                User.email == form.username_or_email.data
            )
        ).first()
        
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f'¡Bienvenido, {user.username}!', 'exito')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Usuario/correo o contraseña incorrectos.', 'error')
    
    return render_template('login.html', form=form)


def register():
    """Registrar nuevo usuario"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        # Crear nuevo usuario
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('¡Registro exitoso! Ahora inicia sesión.', 'exito')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)


def logout():
    """Cerrar sesión"""
    logout_user()
    flash('Sesión cerrada correctamente.', 'exito')
    return redirect(url_for('login'))


# ===== RUTAS DE ADMINISTRACIÓN =====

def admin_required(f):
    """Decorador para verificar si el usuario es admin"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Acceso denegado. Solo administradores.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


@login_required
@admin_required
def admin_panel():
    """Panel de administración - ver todos los usuarios"""
    # Búsqueda y paginación
    q = request.args.get('q', '').strip()
    page = int(request.args.get('page', 1))
    per_page = 10

    query = User.query
    if q:
        like = f"%{q}%"
        query = query.filter(sqlalchemy.or_(User.username.ilike(like), User.email.ilike(like)))

    total = query.count()
    usuarios = query.order_by(User.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()

    # Datos para paginación
    total_pages = (total + per_page - 1) // per_page if total > 0 else 1

    return render_template('admin.html', usuarios=usuarios, q=q, page=page, total_pages=total_pages, total=total)


@login_required
@admin_required
def admin_edit_user(user_id):
    """Editar usuario (cambiar contraseña o permisos admin) usando WTForms"""
    usuario = User.query.get_or_404(user_id)

    form = AdminEditForm(obj=usuario)

    if form.validate_on_submit():
        username = form.username.data.strip()
        email = form.email.data.strip()
        password = form.password.data or ''
        is_admin = bool(form.is_admin.data)

        # Verificar unicidad de username y email (excepto para el mismo usuario)
        if username and username != usuario.username:
            if User.query.filter_by(username=username).first():
                flash('Este nombre de usuario ya existe.', 'error')
                return redirect(url_for('admin_edit_user', user_id=user_id))

        if email and email != usuario.email:
            if User.query.filter_by(email=email).first():
                flash('Este correo ya está registrado.', 'error')
                return redirect(url_for('admin_edit_user', user_id=user_id))

        # Actualizar datos
        usuario.username = username
        usuario.email = email
        if password:
            usuario.set_password(password)
        usuario.is_admin = is_admin

        db.session.commit()
        flash(f'Usuario {usuario.username} actualizado correctamente.', 'exito')
        return redirect(url_for('admin_panel'))

    return render_template('admin_edit_user.html', usuario=usuario, form=form)


@login_required
@admin_required
def admin_delete_user(user_id):
    """Eliminar usuario"""
    usuario = User.query.get_or_404(user_id)
    
    # Evitar que se elimine a sí mismo
    if usuario.id == current_user.id:
        flash('No puedes eliminar tu propia cuenta.', 'error')
        return redirect(url_for('admin_panel'))
    
    username = usuario.username
    db.session.delete(usuario)
    db.session.commit()
    flash(f'Usuario {username} eliminado correctamente.', 'exito')
    return redirect(url_for('admin_panel'))


@login_required
@admin_required
def admin_export():
    """Exportar lista de usuarios a CSV (aplica filtro de búsqueda si se pasa)"""
    import io
    import csv

    q = request.args.get('q', '').strip()
    query = User.query
    if q:
        like = f"%{q}%"
        query = query.filter(sqlalchemy.or_(User.username.ilike(like), User.email.ilike(like)))

    usuarios = query.order_by(User.created_at.desc()).all()

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['id', 'username', 'email', 'is_admin', 'created_at', 'contacts_count'])
    for u in usuarios:
        cw.writerow([u.id, u.username, u.email, 'yes' if u.is_admin else 'no', u.created_at or '', len(u.contacts)])

    output = si.getvalue()
    return (output, 200, {
        'Content-Type': 'text/csv; charset=utf-8',
        'Content-Disposition': 'attachment; filename="usuarios.csv"'
    })


def init_app(app):
    # Registramos las rutas en la app
    
    # Rutas de contactos (protegidas)
    app.add_url_rule('/', 'index', index, methods=['GET'])
    app.add_url_rule('/create', 'create', create, methods=['GET', 'POST'])
    app.add_url_rule('/edit/<int:contact_id>', 'edit', edit, methods=['GET', 'POST'])
    app.add_url_rule('/delete/<int:contact_id>', 'delete', delete, methods=['POST'])
    
    # Rutas de autenticación
    app.add_url_rule('/login', 'login', login, methods=['GET', 'POST'])
    app.add_url_rule('/register', 'register', register, methods=['GET', 'POST'])
    app.add_url_rule('/logout', 'logout', logout, methods=['POST'])
    
    # Rutas de administración
    app.add_url_rule('/admin', 'admin_panel', admin_panel, methods=['GET'])
    app.add_url_rule('/admin/edit/<int:user_id>', 'admin_edit_user', admin_edit_user, methods=['GET', 'POST'])
    app.add_url_rule('/admin/delete/<int:user_id>', 'admin_delete_user', admin_delete_user, methods=['POST'])
    app.add_url_rule('/admin/export', 'admin_export', admin_export, methods=['GET'])

