import sqlite3
from flask import Flask, redirect, render_template, request, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from datetime import timedelta

# Crear una instancia de aplicacion en flask
app = Flask(__name__)
app.secret_key = 'mi_clave_secreta'  # Necesario para usar sesiones
# determinar tiempo de vida de la sesion
app.permanent_session_lifetime = timedelta(minutes=5)  # 30 minutos


# Definir una ruta (pagina principal)
@app.route('/')
def home():
  #return "Hola mundo, desde mi servidor Flask en Replit!!!"
  nombre_usuario = session.get('nombre_usuario')
  return render_template('index.html', nombre_usuario=nombre_usuario)


# Definir la ruta para la pagina de registro
@app.route('/registrar', methods=['GET', 'POST'])
def registrar():
  if request.method == 'POST':
    # Obtener los datos del formulario
    nombre = request.form['nombre']
    email = request.form['email']
    password = request.form['password']

    # Mostrar los datos en la consola
    print("Nuevo usuario registrado:")
    print(f"Nombre: {nombre}")
    print(f"Email: {email}")
    print(f"Password: {password}")

    # Hashear la contraseña
    password_hashed = generate_password_hash(password)
    print(f"Password hasheada: {password_hashed}")

    try:
      # Conectar a la base de datos
      conn = sqlite3.connect('database.db')
      cursor = conn.cursor()
      # Insertar el nuevo usuario en la base de datos
      cursor.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)', (nombre, email, password_hashed))
      # Guardar los cambios y cerrar la conexión
      conn.commit()
      conn.close()

      # Guardar el nombre del usuario en la sesión
      session['nombre_usuario'] = nombre
      
      # Mensaje de éxito
      flash('¡Registro exitoso! Bienvenido a la aplicación.', 'success')

      # Redirigir a la pagina principal
      return redirect(url_for('home'))
    
    except sqlite3.IntegrityError as e:
      if 'email' in str(e):
        flash('Error: Este email ya está registrado. Usa otro email.', 'error')
      elif 'username' in str(e):
        flash('Error: Este nombre de usuario ya existe. Elige otro nombre.', 'error')
      else:
        flash('Error: Ya existe un usuario con estos datos.', 'error')
    except Exception as e:
      flash('Error inesperado al registrar usuario. Inténtalo de nuevo.', 'error')

  return render_template('registro.html')


# Definir la ruta para mostrar usuarios
@app.route('/usuarios')
def usuarios():
  # Conectar a la base de datos
  conn = sqlite3.connect('database.db')
  # Configurar row_factory para acceder por nombre de campo
  conn.row_factory = sqlite3.Row
  cursor = conn.cursor()
  
  # Obtener username y email de todos los usuarios
  cursor.execute('SELECT username, email FROM users')
  usuarios_db = cursor.fetchall()
  
  # Cerrar la conexión
  conn.close()
  
  return render_template('usuarios.html', usuarios=usuarios_db)

# Definir la ruta para login
@app.route('/login', methods=['GET', 'POST'])
def login():
  if request.method == 'POST':
    # Obtener los datos del formulario
    email = request.form['email']
    password = request.form['password']

    try:
      # Conectar a la base de datos
      conn = sqlite3.connect('database.db')
      conn.row_factory = sqlite3.Row
      cursor = conn.cursor()
      
      # Buscar el usuario por email
      cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
      usuario = cursor.fetchone()
      conn.close()

      if usuario and check_password_hash(usuario['password'], password):
        # Login exitoso
        session['nombre_usuario'] = usuario['username']
        flash(f'¡Bienvenido de vuelta, {usuario["username"]}!', 'success')
        return redirect(url_for('home'))
      else:
        # Credenciales incorrectas
        flash('Email o contraseña incorrectos. Inténtalo de nuevo.', 'error')
        
    except Exception as e:
      flash('Error al iniciar sesión. Inténtalo de nuevo.', 'error')

  return render_template('login.html')

# Definir la ruta para logout
@app.route('/logout')
def logout():
  # Limpiar la sesión
  session.pop('nombre_usuario', None)
  # Mensaje de confirmación de logout
  flash('Has cerrado sesión exitosamente. ¡Vuelve pronto!', 'success')
  # Redirigir a la página principal
  return redirect(url_for('home'))


# Manejador de errores 404
@app.errorhandler(404)
def page_not_found(error):
  return render_template('404.html'), 404

# Arrancar el servidor
if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000)
