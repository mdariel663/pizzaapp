import socket
import threading
import json
from utils.logger import logger
from modules.models.abs.database import Database
from server.interfaces import ServerInterface
from server.impl import services as impl_services


class RPCServerImpl(ServerInterface):
    def __init__(
        self,
        db_path,
        host='127.0.0.1',
        port=6000,
        product_service=None,
        unit_service=None,
        dish_service=None,
        sale_service=None,
        user_service=None,
    ):
        self.host = host
        self.port = port
        self.db = Database(db_path)

        # Allow dependency injection of service implementations. If not
        # provided, create default implementations that adapt existing
        # model classes.
        self.product_service = (
            product_service if product_service is not None else impl_services.ProductServiceImpl(self.db)
        )
        self.unit_service = (
            unit_service if unit_service is not None else impl_services.UnitServiceImpl(self.db)
        )
        self.dish_service = (
            dish_service if dish_service is not None else impl_services.DishServiceImpl(self.db)
        )
        # SaleServiceImpl requires a product model; pass the underlying model
        # instance used by ProductServiceImpl if needed.
        if sale_service is not None:
            self.sale_service = sale_service
        else:
            # product impl keeps a Product model instance at _model
            prod_model = getattr(self.product_service, "_model", None)
            self.sale_service = impl_services.SaleServiceImpl(self.db, prod_model)

        self.user_service = user_service if user_service is not None else impl_services.UserServiceImpl(self.db)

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
            if method.startswith('report.'):
                return {'id': req_id, 'result': self._handle_report(method.split('.', 1)[1], params)}
            return {'id': req_id, 'error': f'Unknown method {method}'}
        except Exception as e:
            return {'id': req_id, 'error': str(e)}

    # Handlers delegated to models (same as previous RPC server)
    def _handle_product(self, action, params):
        if action == 'add':
            return self.product_service.add(params.get('name'), params.get('quantity', 0), params.get('unit'), params.get('cost_per_unit', 0), params.get('sellable', 0))
        if action == 'get_all':
            return self.product_service.get_all()
        if action == 'get_by_name':
            return self.product_service.get_by_name(params.get('name'))
        if action == 'update':
            return self.product_service.update(params.get('id'), params.get('name'), params.get('quantity'), params.get('unit'), params.get('cost_per_unit'), params.get('sellable', 0))
        if action == 'delete':
            return self.product_service.delete(params.get('id'))
        if action == 'update_stock':
            return self.product_service.update_stock(params.get('id'), params.get('new_quantity'))
        if action == 'get_by_id':
            return self.product_service.get_by_id(params.get('id'))
        raise ValueError('Unknown product action')

    def _handle_unit(self, action, params):
        if action == 'get_active_unit_names':
            return self.unit_service.get_active_unit_names()
        if action == 'get_all':
            return self.unit_service.get_all()
        if action == 'add':
            return self.unit_service.add(params.get('name'), params.get('active', 1))
        if action == 'set_active':
            return self.unit_service.set_active(params.get('name'), params.get('active', 1))
        raise ValueError('Unknown unit action')

    def _handle_dish(self, action, params):
        if action == 'get_all_dishes':
            return self.dish_service.get_all_dishes()
        if action == 'add_dish':
            return self.dish_service.add_dish(params.get('name'), params.get('price'))
        if action == 'add_ingredient_to_dish':
            return self.dish_service.add_ingredient_to_dish(params.get('dish_id'), params.get('product_id'), params.get('quantity_needed'))
        if action == 'get_ingredients_for_dish':
            return self.dish_service.get_ingredients_for_dish(params.get('dish_id'))
        if action == 'update':
            return self.dish_service.update_dish(params.get('name'), params.get('price'), params.get('dish_id'))
        if action == 'get_by_name':
            return self.dish_service.get_dish_by_name(params.get('name'))
        raise ValueError('Unknown dish action')

    def _handle_sale(self, action, params):
        if action == 'register':
            return self.sale_service.register(params.get('dish_id'), params.get('name'), params.get('quantity'), params.get('total'), params.get('ingredients_used'), params.get('is_product', False))
        if action == 'get_all':
            return getattr(self.sale_service, 'get_all', lambda: [])()
        if action == 'get_summary':
            return getattr(self.sale_service, 'get_summary', lambda: {'total_sales': 0.0, 'total_cost': 0.0, 'profit': 0.0})()
        raise ValueError('Unknown sale action')

    def _handle_user(self, action, params):
        if action == 'check_login':
            ok = self.user_service.check_login(params.get('username'), params.get('password'))
            if ok:
                # remember last successful username for later get_role() calls without username
                self._last_username = params.get('username')
            return ok
        if action == 'create':
            return self.user_service.create(params.get('username'), params.get('password'), params.get('role'))
        if action == 'get_role':
            # Return role for a username (used by client facade to mirror previous UX)
            try:
                username = params.get('username') or getattr(self, '_last_username', None)
                if username:
                    return self.user_service.get_role(username)
                # If no username available, attempt to read from underlying raw model via service impl
                return self.user_service.get_role(None)
            except Exception:
                return None
        raise ValueError('Unknown user action')

    def _handle_report(self, action, params):
        if action == 'summary':
            try:
                # Total sales
                self.db.cur.execute("SELECT SUM(total) FROM sales")
                total_sales = self.db.cur.fetchone()[0] or 0

                # Cost from dishes
                self.db.cur.execute("""
                    SELECT SUM(p.cost_per_unit * di.quantity_needed * s.quantity)
                    FROM sales s
                    JOIN dish_ingredients di ON s.dish_id = di.dish_id
                    JOIN products p ON di.product_id = p.id
                    WHERE s.dish_id IS NOT NULL AND s.dish_id != 0
                """)
                total_cost_dishes = self.db.cur.fetchone()[0] or 0

                # Cost from direct product sales
                self.db.cur.execute("""
                    SELECT SUM(p.cost_per_unit * s.quantity)
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.product_id IS NOT NULL
                """)
                total_cost_products = self.db.cur.fetchone()[0] or 0

                total_cost = total_cost_dishes + total_cost_products
                profit = total_sales - total_cost

                return {'total_sales': float(total_sales), 'total_cost': float(total_cost), 'profit': float(profit)}
            except Exception:
                return {'total_sales': 0.0, 'total_cost': 0.0, 'profit': 0.0}
        raise ValueError('Unknown report action')
