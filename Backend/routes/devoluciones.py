from flask import Blueprint, jsonify, request
from database import conectar

devoluciones_bp = Blueprint('devoluciones', __name__, url_prefix='/devoluciones') 

@devoluciones_bp.route('/', methods=['POST'])
def registrar_devolucion():
    data = request.get_json()
    factura_id = data.get('factura_id')
    producto_id = data.get('producto_id')
    cantidad = data.get('cantidad')
    motivo = data.get('motivo', '')

    conn = conectar('localhost', 'root', '', 'projecto_granja')
    cursor = conn.cursor()

    # Registrar devolución
    cursor.execute(
        "INSERT INTO devoluciones (factura_id, producto_id, cantidad, motivo) VALUES (%s, %s, %s, %s)",
        (factura_id, producto_id, cantidad, motivo)
    )

    # Actualizar stock
    cursor.execute(
        "UPDATE productos SET stock = stock + %s WHERE id=%s",
        (cantidad, producto_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({'msg': 'Devolución registrada'})
