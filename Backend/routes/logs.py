from flask import Blueprint, jsonify, request
from database import conectar

logs_bp = Blueprint('logs', __name__, url_prefix='/logs') 

@logs_bp.route('/', methods=['GET'])
def ver_logs():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, usuario_id, accion, fecha FROM logs ORDER BY fecha DESC LIMIT 100")
    logs = [
        {'id': row[0], 'usuario_id': row[1], 'accion': row[2], 'fecha': str(row[3])}
        for row in cursor.fetchall()
    ]
    cursor.close()
    conn.close()
    return jsonify(logs)
