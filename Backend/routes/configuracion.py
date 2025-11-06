from flask import Blueprint, jsonify, request
from database import conectar

configuracion_bp = Blueprint('configuracion', __name__, url_prefix='/configuracion')

@configuracion_bp.route('/', methods=['GET', 'PUT'])
def configuracion():
    conn = conectar()
    cursor = conn.cursor()

    if request.method == 'GET':
        cursor.execute("SELECT clave, valor FROM configuracion")
        config = {row[0]: row[1] for row in cursor.fetchall()}
        cursor.close()
        conn.close()
        return jsonify(config)

    else:  # método PUT
        data = request.get_json()
        for clave, valor in data.items():
            cursor.execute("UPDATE configuracion SET valor=%s WHERE clave=%s", (valor, clave))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'msg': 'Configuración actualizada'})
