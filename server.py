import json
import os
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

class DatabaseManager:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(DatabaseManager, cls).__new__(cls, *args, **kwargs)
            cls._instance._inicializar()
        return cls._instance

    def _inicializar(self):
        self.archivo = 'productos.json'
        if not os.path.exists(self.archivo):
            self.guardar_datos({
                1: {"id": 1, "nombre": "Teclado", "precio": 25.0, "cantidad": 10},
                2: {"id": 2, "nombre": "Mouse", "precio": 15.0, "cantidad": 15}
            })

    def leer_datos(self):
        if not os.path.exists(self.archivo):
            return {}
        with open(self.archivo, 'r') as f:
            try:
                datos = json.load(f)
                return {int(k): v for k, v in datos.items()}
            except json.JSONDecodeError:
                return {}

    def guardar_datos(self, datos):
        with open(self.archivo, 'w') as f:
            json.dump(datos, f, indent=4)

db_manager = DatabaseManager()

# --- RUTAS REST ---

@app.route('/productos', methods=['GET'])
def obtener_productos():
    productos = db_manager.leer_datos()
    return jsonify(list(productos.values())), 200

@app.route('/productos', methods=['POST'])
def crear_producto():
    productos = db_manager.leer_datos()
    nuevo = request.json
    
    # Calculamos el nuevo ID basándonos en el máximo actual, o empezamos en 1
    nuevo_id = 1 if not productos else max(productos.keys()) + 1
    nuevo['id'] = nuevo_id
    
    productos[nuevo_id] = nuevo
    db_manager.guardar_datos(productos) # Guardamos el cambio en el archivo
    
    return jsonify({"mensaje": "Creado", "producto": nuevo}), 201

@app.route('/productos/<int:id>', methods=['PUT'])
def editar_producto(id):
    productos = db_manager.leer_datos()
    if id in productos:
        productos[id].update(request.json)
        db_manager.guardar_datos(productos) # Guardamos el cambio
        return jsonify({"mensaje": "Editado", "producto": productos[id]}), 200
    return jsonify({"error": "No encontrado"}), 404

@app.route('/productos/<int:id>', methods=['DELETE'])
def borrar_producto(id):
    productos = db_manager.leer_datos()
    if id in productos:
        eliminado = productos.pop(id)
        db_manager.guardar_datos(productos) # Guardamos el cambio
        return jsonify({"mensaje": "Borrado", "producto": eliminado}), 200
    return jsonify({"error": "No encontrado"}), 404

@app.route('/productos/<int:id>/vender', methods=['POST'])
def vender_producto(id):
    productos = db_manager.leer_datos()
    if id in productos:
        producto = productos[id]
        cantidad = int(producto.get('cantidad', 0))
        if cantidad > 1:
            producto['cantidad'] = cantidad - 1
            db_manager.guardar_datos(productos)
            return jsonify({"mensaje": "Vendido", "agotado": False, "producto": producto}), 200
        else:
            eliminado = productos.pop(id)
            db_manager.guardar_datos(productos)
            return jsonify({"mensaje": "Agotado", "agotado": True, "producto": eliminado}), 200
    return jsonify({"error": "No encontrado"}), 404

if __name__ == '__main__':
    app.run(port=8080)