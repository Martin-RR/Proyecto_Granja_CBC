from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import conectar
from datetime import datetime

# =====================================================
# === CONFIGURACIÓN DEL BLUEPRINT DE COMPRAS
# =====================================================
compras_bp = Blueprint('compras', __name__, url_prefix='/compras')


# =====================================================
# === RUTA: Registrar una compra
# =====================================================
@compras_bp.route('/comprar', methods=['POST'])
@jwt_required()
def comprar():
    """
    Procesa una compra:
    - Verifica el stock de los productos.
    - Calcula el total.
    - Registra la factura y los detalles.
    - Descuenta el stock.
    """
    data = request.get_json()
    productos = data.get('productos')
    usuario_id = get_jwt_identity()

    conn = conectar()
    cursor = conn.cursor()

    try:
        # ===========================
        # 1️⃣ Validar existencia y stock
        # ===========================
        for item in productos:
            cursor.execute("SELECT stock FROM productos WHERE id = %s", (item['producto_id'],))
            row = cursor.fetchone()

            if not row:
                return jsonify({'msg': f"Producto {item['producto_id']} no existe"}), 404

            if row[0] < item['cantidad']:
                return jsonify({'msg': f"Stock insuficiente para producto {item['producto_id']}"}), 400

        # ===========================
        # 2️⃣ Calcular total de la compra
        # ===========================
        total = 0
        for item in productos:
            cursor.execute("SELECT precio FROM productos WHERE id = %s", (item['producto_id'],))
            precio = cursor.fetchone()[0]
            total += precio * item['cantidad']

        # ===========================
        # 3️⃣ Registrar factura
        # ===========================
        fecha = datetime.now().date()
        cursor.execute("""
            INSERT INTO facturas (usuario_id, fecha, total)
            VALUES (%s, %s, %s)
        """, (usuario_id, fecha, total))
        factura_id = cursor.lastrowid

        # ===========================
        # 4️⃣ Registrar detalle y actualizar stock
        # ===========================
        for item in productos:
            cursor.execute("SELECT precio FROM productos WHERE id = %s", (item['producto_id'],))
            precio = cursor.fetchone()[0]

            # Insertar detalle de la compra
            cursor.execute("""
                INSERT INTO detalle_factura (factura_id, producto_id, cantidad, precio_unitario)
                VALUES (%s, %s, %s, %s)
            """, (factura_id, item['producto_id'], item['cantidad'], precio))

            # Descontar stock del producto
            cursor.execute("""
                UPDATE productos
                SET stock = stock - %s
                WHERE id = %s
            """, (item['cantidad'], item['producto_id']))

        # ===========================
        # 5️⃣ Confirmar transacción
        # ===========================
        conn.commit()
        return jsonify({
            'msg': 'Compra realizada correctamente ✅',
            'factura_id': factura_id
        }), 201

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500

    finally:
        cursor.close()
        conn.close()

@compras_bp.route('/factura/<int:factura_id>', methods=['GET'])
@jwt_required()
def obtener_factura(factura_id):
    conn = conectar()
    cursor = conn.cursor()

    try:
        # Obtener factura
        cursor.execute("SELECT usuario_id, fecha, total FROM facturas WHERE id = %s", (factura_id,))
        factura = cursor.fetchone()
        if not factura:
            return jsonify({"msg": "Factura no encontrada"}), 404

        usuario_id, fecha, total = factura

        # Obtener usuario
        cursor.execute("SELECT nombre FROM usuarios WHERE id = %s", (usuario_id,))
        usuario_row = cursor.fetchone()
        nombre_usuario = usuario_row[0] if usuario_row else "Desconocido"

        # Obtener detalles de la factura
        cursor.execute("""
            SELECT p.nombre, d.cantidad, d.precio_unitario
            FROM detalle_factura d
            JOIN productos p ON d.producto_id = p.id
            WHERE d.factura_id = %s
        """, (factura_id,))
        productos_db = cursor.fetchall()

        productos = []
        for nombre, cantidad, precio_unitario in productos_db:
            productos.append({
                "nombre": nombre,
                "cantidad": cantidad,
                "precio": precio_unitario,
                "subtotal": cantidad * precio_unitario
            })

        return jsonify({
            "factura_id": factura_id,
            "fecha": fecha.strftime("%Y-%m-%d %H:%M:%S"),
            "cliente": nombre_usuario,
            "productos": productos,
            "total": total
        })

    finally:
        cursor.close()
        conn.close()
