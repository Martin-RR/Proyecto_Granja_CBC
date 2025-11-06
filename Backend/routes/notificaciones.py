from flask import Blueprint, jsonify, request
from database import conectar

notificaciones_bp = Blueprint('notificaciones', __name__, url_prefix='/notificaciones')

@notificaciones_bp.route('/', methods=['POST'])
def enviar_notificacion():
    data = request.get_json()
    mensaje = data.get('mensaje')
    para_usuario = data.get('usuario_id')
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notificaciones (usuario_id, mensaje) VALUES (%s, %s)", (para_usuario, mensaje))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'msg': 'Notificación enviada'})

