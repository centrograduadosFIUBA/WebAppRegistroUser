import sqlite3
from flask import Flask, redirect, render_template, request, url_for, session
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
    password_hashed = generate_password_hash(password, method='sha256')
    print(f"Password hasheada: {password_hashed}")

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

    # Redirigir a la pagina principal
    return redirect(url_for('home'))

  return render_template('registro.html')


# Definir la ruta para mostrar usuarios
@app.route('/usuarios')
def usuarios():
  # Conectar a la base de datos
  conn = sqlite3.connect('database.db')
  cursor = conn.cursor()
  
  # Obtener todos los usuarios
  cursor.execute('SELECT username FROM users')
  usuarios_db = cursor.fetchall()
  
  # Cerrar la conexión
  conn.close()
  
  # Convertir la lista de tuplas a lista de strings
  usuarios_lista = [usuario[0] for usuario in usuarios_db]
  
  return render_template('usuarios.html', usuarios=usuarios_lista)

# Definir la ruta para logout
@app.route('/logout')
def logout():
  # Limpiar la sesión
  session.pop('nombre_usuario', None)
  # Redirigir a la página principal
  return redirect(url_for('home'))


# Arrancar el servidor
if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000)
