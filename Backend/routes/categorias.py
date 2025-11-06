from flask import Blueprint, jsonify, request
from database import conectar

categorias_bp = Blueprint('categorias', __name__, url_prefix='/categorias')

@categorias_bp.route('/', methods=['GET'])
def listar_categorias():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre FROM categorias")
    categorias = [{'id': row[0], 'nombre': row[1]} for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return jsonify(categorias)

@categorias_bp.route('/', methods=['POST'])
def agregar_categoria():
    data = request.get_json()
    nombre = data.get('nombre')
    conn = conectar('localhost', 'root', '', 'projecto_granja')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO categorias (nombre) VALUES (%s)", (nombre,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'msg': 'Categoría agregada'}), 201

@categorias_bp.route('/<int:categoria_id>', methods=['PUT'])
def editar_categoria(categoria_id):
    data = request.get_json()
    nuevo_nombre = data.get('nombre')
    conn = conectar('localhost', 'root', '', 'projecto_granja')
    cursor = conn.cursor()
    cursor.execute("UPDATE categorias SET nombre=%s WHERE id=%s", (nuevo_nombre, categoria_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'msg': 'Categoría actualizada'})

@categorias_bp.route('/<int:categoria_id>', methods=['DELETE'])
def eliminar_categoria(categoria_id):
    conn = conectar('localhost', 'root', '', 'projecto_granja')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM categorias WHERE id=%s", (categoria_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'msg': 'Categoría eliminada'})

