from flask import Flask, redirect, render_template, request, url_for

# Crear una instancia de aplicacion en flask
app = Flask(__name__)


# Definir una ruta (pagina principal)
@app.route('/')
def home():
  #return "Hola mundo, desde mi servidor Flask en Replit!!!"
  return render_template('index.html')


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

    # Redirigir a la pagina principal
    return redirect(url_for('home'))

  return render_template('registro.html')


# Arrancar el servidor
if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000)
