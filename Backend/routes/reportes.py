from flask import Blueprint, jsonify, request
from database import conectar

reportes_bp = Blueprint('reportes', __name__, url_prefix='/reportes') 

@reportes_bp.route('/ventas', methods=['GET'])
def reporte_ventas():
    filtro = request.args.get('filtro', 'total')  # total, producto, usuario
    conn = conectar()
    cursor = conn.cursor()
    if filtro == 'producto':
        cursor.execute("SELECT p.nombre, SUM(df.cantidad) as total_vendidos FROM detalle_factura df JOIN productos p ON df.producto_id = p.id GROUP BY p.nombre ORDER BY total_vendidos DESC")
        data = [{'producto': row[0], 'total_vendidos': int(row[1])} for row in cursor.fetchall()]
    elif filtro == 'usuario':
        cursor.execute("SELECT u.nombre, COUNT(f.id) as total_facturas FROM facturas f JOIN usuarios u ON f.usuario_id = u.id GROUP BY u.nombre ORDER BY total_facturas DESC")
        data = [{'usuario': row[0], 'total_facturas': int(row[1])} for row in cursor.fetchall()]
    else:
        cursor.execute("SELECT COUNT(*), SUM(total) FROM facturas")
        row = cursor.fetchone()
        data = {'total_ventas': int(row[0]), 'ingresos_totales': float(row[1]) if row[1] else 0}
    cursor.close()
    conn.close()
    return jsonify(data)

       ## no funciona ##
