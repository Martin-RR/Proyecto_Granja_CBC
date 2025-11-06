from flask import Blueprint, jsonify, request
from database import conectar
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

facturas_bp = Blueprint('facturas', __name__, url_prefix='/facturas')

# ======================================================
# 🛒 Ruta para realizar la compra (crear factura)
# ======================================================
@facturas_bp.route('/comprar', methods=['POST'])
@jwt_required()
def comprar():
    data = request.get_json()
    productos = data.get('productos')
    usuario_id = int(get_jwt_identity())  # Convertir a entero

    conn = conectar()
    cursor = conn.cursor()
    total = 0

    # Obtener el nombre del usuario
    cursor.execute("SELECT nombre FROM usuarios WHERE id=%s", (usuario_id,))
    usuario_row = cursor.fetchone()
    if not usuario_row:
        cursor.close()
        conn.close()
        return jsonify({'msg': 'Usuario no encontrado'}), 404
    nombre_usuario = usuario_row[0]

    # Validar stock y calcular total
    for item in productos:
        cursor.execute("SELECT stock, precio FROM productos WHERE id=%s", (item['producto_id'],))
        row = cursor.fetchone()
        if not row or row[0] < item['cantidad']:
            cursor.close()
            conn.close()
            return jsonify({'msg': f'Stock insuficiente para producto {item["producto_id"]}'}), 400
        total += float(row[1]) * item['cantidad']  # ✅ Asegurar número real

    # Crear factura
    fecha = datetime.now().date()
    cursor.execute(
        "INSERT INTO facturas (usuario_id, fecha, total) VALUES (%s, %s, %s)",
        (usuario_id, fecha, total)
    )
    factura_id = cursor.lastrowid

    # Insertar detalles y actualizar stock
    for item in productos:
        cursor.execute("SELECT precio FROM productos WHERE id=%s", (item['producto_id'],))
        precio = float(cursor.fetchone()[0])  # ✅ Convertir a float
        cursor.execute(
            "INSERT INTO detalle_factura (factura_id, producto_id, cantidad, precio_unitario) VALUES (%s, %s, %s, %s)",
            (factura_id, item['producto_id'], item['cantidad'], precio)
        )
        cursor.execute(
            "UPDATE productos SET stock = stock - %s WHERE id=%s",
            (item['cantidad'], item['producto_id'])
        )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        'msg': 'Compra realizada con éxito',
        'factura_id': factura_id,
        'nombre_usuario': nombre_usuario
    })


# ======================================================
# 🧾 Ruta para obtener los datos completos de una factura
# ======================================================
@facturas_bp.route('/factura/<int:factura_id>', methods=['GET'])
@jwt_required()
def obtener_factura(factura_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    # Obtener encabezado de la factura
    cursor.execute("""
        SELECT f.id AS factura_id, f.fecha, f.total, u.nombre AS cliente
        FROM facturas f
        JOIN usuarios u ON f.usuario_id = u.id
        WHERE f.id = %s
    """, (factura_id,))
    factura = cursor.fetchone()

    if not factura:
        cursor.close()
        conn.close()
        return jsonify({'msg': 'Factura no encontrada'}), 404

    # ✅ Asegurar que total sea float
    factura['total'] = float(factura['total'])

    # Obtener productos de la factura
    cursor.execute("""
        SELECT p.nombre, df.cantidad, df.precio_unitario AS precio,
               (df.cantidad * df.precio_unitario) AS subtotal
        FROM detalle_factura df
        JOIN productos p ON df.producto_id = p.id
        WHERE df.factura_id = %s
    """, (factura_id,))
    productos_raw = cursor.fetchall()

    # Convertir valores numéricos correctamente
    productos = []
    for item in productos_raw:
        productos.append({
            "nombre": item["nombre"],
            "cantidad": int(item["cantidad"]),
            "precio": float(item["precio"]),
            "subtotal": float(item["subtotal"])
        })

    cursor.close()
    conn.close()

    factura['productos'] = productos
    return jsonify(factura)
