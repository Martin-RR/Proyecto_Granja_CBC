from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from database import conectar
from flask_cors import CORS

usuarios_bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

@usuarios_bp.route('/', methods=['GET'])
def listar_usuarios():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, email, rol FROM usuarios")
    usuarios = [{'id': r[0], 'nombre': r[1], 'email': r[2], 'rol': r[3]} for r in cursor.fetchall()]
    cursor.close()
    conn.close()
    return jsonify(usuarios)

@usuarios_bp.route('/login', methods=['POST'])
def login_usuario():
    data = request.get_json()
    email = data.get('email')
    clave = data.get('clave')

    if not email or not clave:
        return jsonify({'msg': 'Faltan datos'}), 400

    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, email, rol, clave FROM usuarios WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if not user:
            return jsonify({'msg': 'Usuario no encontrado'}), 404

        # Verificar contraseña
        if not check_password_hash(user[4], str(clave)):
            return jsonify({'msg': 'Clave incorrecta'}), 401

        # ✅ Token con el ID como identidad
        #access_token = create_access_token(identity=str(usuarios_id))
        #access_token = create_access_token(identity=str(user[0]))
        access_token = create_access_token(identity=str(user[0]))


        return jsonify({
            'id': user[0],
            'nombre': user[1],
            'email': user[2],
            'rol': user[3],
            'access_token': access_token
        })

    except Exception as e:
        print(str(e))
        return jsonify({'msg': str(e)}), 500


@usuarios_bp.route('/registro', methods=['POST'])
def registrar_usuario():
    data = request.get_json()
    nombre = data.get('nombre')
    email = data.get('email')
    clave = data.get('clave')

    if not nombre or not email or not clave:
        return jsonify({'msg': 'Faltan datos'}), 400

    hashed_password = generate_password_hash(str(clave))  
    rol = 'usuario'

    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nombre, email, clave, rol) VALUES (%s, %s, %s, %s)",
            (nombre, email, hashed_password, rol)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'msg': 'Usuario registrado'})
    except Exception as e:
        return jsonify({'msg': str(e)}), 500


@usuarios_bp.route('/eliminar/<int:usuario_id>', methods=['DELETE'])
def eliminar_usuario(usuario_id):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE id=%s", (usuario_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'msg': 'Usuario eliminado correctamente'})
    except Exception as e:
        return jsonify({'msg': str(e)}), 500


@usuarios_bp.route('/actualizar/<int:usuarios_id>', methods=['PUT'])
def actualizar_usuarios(usuarios_id):
    data = request.get_json()
    nombre = data.get('nombre')
    email = data.get('email')
    clave = data.get('clave')
    rol = data.get('rol')

    # Hashear la contraseña solo si se envió una nueva
    if clave:
        clave = generate_password_hash(clave)

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE usuarios SET nombre=%s, email=%s, clave=%s, rol=%s WHERE id=%s", 
        (nombre, email, clave, rol, usuarios_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'msg': 'Usuario Actualizado'})


@usuarios_bp.route('/<int:usuario_id>/rol', methods=['PUT'])
def cambiar_rol(usuario_id):
    data = request.get_json()
    nuevo_rol = data.get('rol')
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET rol=%s WHERE id=%s", (nuevo_rol, usuario_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'msg': 'Rol actualizado'})

# 🔎 Buscar usuario por ID
@usuarios_bp.route('/<int:usuarios_id>', methods=['GET'])
def obtener_usuario(usuario_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, email, rol FROM usuarios WHERE id = %s", (usuario_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if row:
        return jsonify({'id': row[0], 'nombre': row[1], 'email': row[2], 'rol': row[3]})
    else:
        return jsonify({'msg': 'Usuario no encontrado'}), 404

# 🔎 Buscar usuarios por nombre
@usuarios_bp.route('/buscar', methods=['GET'])
def buscar_usuario():
    nombre = request.args.get('nombre')  # /usuarios/buscar?nombre=Pedro
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, email, rol FROM usuarios WHERE nombre LIKE %s", (f"%{nombre}%",))
    usuarios = [{'id': r[0], 'nombre': r[1], 'email': r[2], 'rol': r[3]} for r in cursor.fetchall()]
    cursor.close()
    conn.close()
    
    if usuarios:
        return jsonify(usuarios)
    else:
        return jsonify({'msg': 'No se encontraron usuarios'}), 404