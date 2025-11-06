from flask import Blueprint, jsonify, request
from database import conectar
from flask_cors import CORS

productos_bp = Blueprint('productos', __name__, url_prefix='/productos')
CORS(productos_bp)

# =====================================================
# === RUTA: Obtener todos los productos
# =====================================================
@productos_bp.route('/', methods=['GET'])
def obtener_productos():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            p.id, p.nombre, p.precio, p.stock, 
            p.imagen_url, 
            c.nombre AS categoria,
            u.nombre AS unidad
        FROM productos p
        LEFT JOIN categorias c ON p.id_categorias = c.id
        LEFT JOIN unidades u ON p.unidades_id = u.id
    """)
    productos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(productos), 200


# =====================================================
# === RUTA: Obtener producto por ID
# =====================================================
@productos_bp.route('/<int:producto_id>', methods=['GET'], strict_slashes=False)
def obtener_producto(producto_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, nombre, precio, id_categorias, stock, unidades_id, 
               imagen_url, fecha_ingreso, fecha_vencimiento
        FROM productos
        WHERE id = %s
    """, (producto_id,))
    producto = cursor.fetchone()
    cursor.close()
    conn.close()

    if not producto:
        return jsonify({'error': 'Producto no encontrado'}), 404

    return jsonify(producto), 200


# =====================================================
# === RUTA: Agregar nuevo producto
# =====================================================
@productos_bp.route('/', methods=['POST'])
def agregar_producto():
    data = request.get_json()
    nombre = data.get('nombre')
    precio = data.get('precio')
    id_categorias = data.get('id_categorias')
    stock = data.get('stock', 0)
    unidades_id = data.get('unidades_id')
    imagen_url = data.get('imagen_url')
    fecha_ingreso = data.get('fecha_ingreso')
    fecha_vencimiento = data.get('fecha_vencimiento')

    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO productos 
                (nombre, precio, id_categorias, stock, unidades_id, imagen_url, fecha_ingreso, fecha_vencimiento)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (nombre, precio, id_categorias, stock, unidades_id, imagen_url, fecha_ingreso, fecha_vencimiento))
        
        conn.commit()
        return jsonify({'msg': 'Producto agregado correctamente ✅'}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500

    finally:
        cursor.close()
        conn.close()


# =====================================================
# === RUTA: Actualizar producto existente
# =====================================================
@productos_bp.route('/<int:producto_id>', methods=['PUT'], strict_slashes=False)
def actualizar_producto(producto_id):
    data = request.get_json()
    nombre = data.get('nombre')
    precio = data.get('precio')
    id_categorias = data.get('id_categorias')
    stock = data.get('stock')
    unidades_id = data.get('unidades_id')
    imagen_url = data.get('imagen_url')
    fecha_ingreso = data.get('fecha_ingreso')
    fecha_vencimiento = data.get('fecha_vencimiento') or None

    conn = conectar()
    cursor = conn.cursor()

    # Verificar si el producto existe
    cursor.execute("SELECT id FROM productos WHERE id = %s", (producto_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.close()
        return jsonify({'error': 'Producto no encontrado'}), 404

    cursor.execute("""
        UPDATE productos 
        SET nombre = %s,
            precio = %s,
            id_categorias = %s,
            stock = %s,
            unidades_id = %s,
            imagen_url = %s,
            fecha_ingreso = %s,
            fecha_vencimiento = %s
        WHERE id = %s
    """, (nombre, precio, id_categorias, stock, unidades_id, imagen_url,
          fecha_ingreso, fecha_vencimiento, producto_id))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({'msg': 'Producto actualizado correctamente ✅'}), 200


# =====================================================
# === RUTA: Eliminar producto
# =====================================================
@productos_bp.route('/<int:producto_id>/', methods=['DELETE'], strict_slashes=False)
def eliminar_producto(producto_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE id = %s", (producto_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'msg': 'Producto eliminado correctamente ✅'}), 200


# =====================================================
# === RUTA: Obtener categorías
# =====================================================
@productos_bp.route('/categorias', methods=['GET'])
def obtener_categorias():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre FROM categorias")
    categorias = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(categorias), 200


# =====================================================
# === RUTA: Obtener unidades
# =====================================================
@productos_bp.route('/unidades', methods=['GET'])
def obtener_unidades():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, descripcion FROM unidades")
    unidades = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(unidades), 200
