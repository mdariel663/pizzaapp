import socket
import threading
import json
from utils.logger import logger
from modules.models.abs.database import Database
from models.unit import Unit
from models.product import Product
from models.dish import Dish
from models.sale import Sale
from models.user import User
from server.interfaces import ServerInterface


class RPCServerImpl(ServerInterface):
    def __init__(self, db_path, host='127.0.0.1', port=6000):
        self.host = host
        self.port = port
        self.db = Database(db_path)
        # instantiate server-side models
        self.unit_model = Unit(self.db)
        self.product_model = Product(self.db)
        self.dish_model = Dish(self.db)
        self.user_model = User(self.db)
        self.sale_model = Sale(self.db, self.product_model)
        self._stop = threading.Event()

    def start(self):
        t = threading.Thread(target=self._serve_forever, daemon=True)
        t.start()
        logger.info(f"RPCServerImpl started on {self.host}:{self.port}")
        return t

    def stop(self):
        self._stop.set()

    def _serve_forever(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((self.host, self.port))
            s.listen(5)
            while not self._stop.is_set():
                try:
                    conn, addr = s.accept()
                    threading.Thread(target=self._handle_client, args=(conn, addr), daemon=True).start()
                except Exception as e:
                    logger.error(f"Error accepting connection: {e}")

    def _handle_client(self, conn, addr):
        with conn:
            try:
                buf = b''
                while True:
                    data = conn.recv(4096)
                    if not data:
                        break
                    buf += data
                    while b"\n" in buf:
                        line, buf = buf.split(b"\n", 1)
                        try:
                            req = json.loads(line.decode('utf-8'))
                            resp = self._dispatch(req)
                        except Exception as e:
                            resp = {'id': None, 'error': str(e)}
                        resp_bytes = (json.dumps(resp) + '\n').encode('utf-8')
                        conn.sendall(resp_bytes)
            except Exception as e:
                logger.error(f"Client handler error {addr}: {e}")

    def _dispatch(self, req):
        req_id = req.get('id')
        method = req.get('method')
        params = req.get('params') or {}
        try:
            if method.startswith('product.'):
                return {'id': req_id, 'result': self._handle_product(method.split('.', 1)[1], params)}
            if method.startswith('unit.'):
                return {'id': req_id, 'result': self._handle_unit(method.split('.', 1)[1], params)}
            if method.startswith('dish.'):
                return {'id': req_id, 'result': self._handle_dish(method.split('.', 1)[1], params)}
            if method.startswith('sale.'):
                return {'id': req_id, 'result': self._handle_sale(method.split('.', 1)[1], params)}
            if method.startswith('user.'):
                return {'id': req_id, 'result': self._handle_user(method.split('.', 1)[1], params)}
            return {'id': req_id, 'error': f'Unknown method {method}'}
        except Exception as e:
            return {'id': req_id, 'error': str(e)}

    # Handlers delegated to models (same as previous RPC server)
    def _handle_product(self, action, params):
        if action == 'add':
            return self.product_model.add(params.get('name'), params.get('quantity', 0), params.get('unit'), params.get('cost_per_unit', 0), params.get('sellable', 0))
        if action == 'get_all':
            return self.product_model.get_all()
        if action == 'get_by_name':
            return self.product_model.get_by_name(params.get('name'))
        if action == 'update':
            return self.product_model.update_product(params.get('id'), params.get('name'), params.get('quantity'), params.get('unit'), params.get('cost_per_unit'), params.get('sellable', 0))
        if action == 'delete':
            return self.product_model.delete_from_id(params.get('id'))
        if action == 'update_stock':
            return self.product_model.update_stock(params.get('id'), params.get('new_quantity'))
        if action == 'get_by_id':
            return self.product_model.get_by_id(params.get('id'))
        raise ValueError('Unknown product action')

    def _handle_unit(self, action, params):
        if action == 'get_active_unit_names':
            return self.unit_model.get_active_unit_names()
        if action == 'get_all':
            return self.unit_model.get_all()
        if action == 'add':
            return self.unit_model.add(params.get('name'), params.get('active', 1))
        if action == 'set_active':
            return self.unit_model.set_active(params.get('name'), params.get('active', 1))
        raise ValueError('Unknown unit action')

    def _handle_dish(self, action, params):
        if action == 'get_all_dishes':
            return self.dish_model.get_all_dishes()
        if action == 'add_dish':
            return self.dish_model.add_dish(params.get('name'), params.get('price'))
        if action == 'add_ingredient_to_dish':
            return self.dish_model.add_ingredient_to_dish(params.get('dish_id'), params.get('product_id'), params.get('quantity_needed'))
        if action == 'get_ingredients_for_dish':
            return self.dish_model.get_ingredients_for_dish(params.get('dish_id'))
        raise ValueError('Unknown dish action')

    def _handle_sale(self, action, params):
        if action == 'register':
            return self.sale_model.register(params.get('dish_id'), params.get('name'), params.get('quantity'), params.get('total'), params.get('ingredients_used'), params.get('is_product', False))
        raise ValueError('Unknown sale action')

    def _handle_user(self, action, params):
        if action == 'check_login':
            return self.user_model.check_login(params.get('username'), params.get('password'))
        if action == 'create':
            return self.user_model.create(params.get('username'), params.get('password'), params.get('role'))
        raise ValueError('Unknown user action')
