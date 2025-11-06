from flask import Flask
from flask_cors import CORS
from flasgger import Swagger
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash, check_password_hash

# Importar blueprints
from routes.usuarios import usuarios_bp
from routes.productos import productos_bp
from routes.facturas import facturas_bp
from routes.categorias import categorias_bp
from routes.compras import compras_bp
from routes.configuracion import configuracion_bp
from routes.devoluciones import devoluciones_bp
from routes.reportes import reportes_bp
from routes.logs import logs_bp
from routes.notificaciones import notificaciones_bp

app = Flask(__name__)


# ✅ Configuración CORS actualizada para permitir Live Server y otros entornos locales
CORS(app, resources={r"/*": {"origins": [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:3000",
    "http://localhost:3000"
]}}, supports_credentials=True)

# Swagger y JWT
swagger = Swagger(app)
app.config['JWT_SECRET_KEY'] = 'tu_clave_secreta'
jwt = JWTManager(app)

# Registrar blueprints
app.register_blueprint(usuarios_bp)
app.register_blueprint(productos_bp)
app.register_blueprint(facturas_bp)
app.register_blueprint(categorias_bp)
app.register_blueprint(compras_bp)
app.register_blueprint(configuracion_bp)
app.register_blueprint(devoluciones_bp)
app.register_blueprint(reportes_bp)
app.register_blueprint(logs_bp)
app.register_blueprint(notificaciones_bp)

# Rutas simples de prueba
@app.route('/')
def home():
    return {"msg": "API Granja CBC funcionando 🚜"}

@app.route("/ping", methods=["GET"])
def ping():
    return {"msg": "pong"}, 200

if __name__ == "__main__":
    app.run(debug=True)
