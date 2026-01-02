import socket
import threading
import json
from typing import Any, Dict, Optional
from infrastructure.repositories.user_repository_sqlite import SQLiteUserRepository
from modules.models.abs.database import DatabaseManager
from utils.logger import logger
from server.interfaces import ServerInterface
from server.impl import services as impl_services


class MethodHandler:
    def __init__(self, service: Any, action: str):
        self.service = service
        self.action = action

    def execute(self, params: Optional[Dict[str, Any]] = None) -> Any:
        params = params or {}
        handler = getattr(self.service, self.action, None)
        if not handler:
            raise ValueError(f"Handler {self.action} not found")
        return handler(**params)


class MethodDispatcher:
    def __init__(self):
        self._handlers: Dict[str, MethodHandler] = {}

    def register_service(self, prefix: str, service: Any, actions: list[str]) -> None:
        for action in actions:
            method_name = f"{prefix}.{action}"
            self._handlers[method_name] = MethodHandler(service, action)

    def register_handler(self, method: str, handler: MethodHandler) -> None:
        self._handlers[method] = handler

    def handle(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        if method not in self._handlers:
            raise ValueError(f"Unknown method: {method}")
        return self._handlers[method].execute(params)


class RPCServerImpl(ServerInterface):
    def __init__(
        self,
        db_path,
        host="127.0.0.1",
        port=6000,
        product_service=None,
        unit_service=None,
        dish_service=None,
        sale_service=None,
        user_service=None,
    ):
        self.host = host
        self.port = port
        self.db = DatabaseManager(db_path)
        self.repo = SQLiteUserRepository(self.db)

        # Allow dependency injection of service implementations. If not
        # provided, create default implementations that adapt existing
        # model classes.
        self.product_service = (
            product_service
            if product_service is not None
            else impl_services.ProductServiceImpl(self.db)
        )
        self.unit_service = (
            unit_service
            if unit_service is not None
            else impl_services.UnitServiceImpl(self.db)
        )
        self.dish_service = (
            dish_service
            if dish_service is not None
            else impl_services.DishServiceImpl(self.db)
        )
        # SaleServiceImpl requires a product model; pass the underlying model
        # instance used by ProductServiceImpl if needed.
        if sale_service is not None:
            self.sale_service = sale_service
        else:
            # product impl keeps a Product model instance at _model
            prod_model = getattr(self.product_service, "_model", None)
            self.sale_service = impl_services.SaleServiceImpl(self.db, prod_model)

        self.user_service = (
            user_service
            if user_service is not None
            else impl_services.UserServiceImpl(self.repo)
        )

        self._stop = threading.Event()
        self._dispatcher = self._setup_dispatcher()

    def _setup_dispatcher(self) -> MethodDispatcher:
        dispatcher = MethodDispatcher()

        product_actions = [
            "add",
            "get_all",
            "get_by_name",
            "update",
            "delete",
            "update_stock",
            "get_by_id",
        ]
        dispatcher.register_service("product", self.product_service, product_actions)

        unit_actions = ["get_active_unit_names", "get_all", "add", "set_active"]
        dispatcher.register_service("unit", self.unit_service, unit_actions)

        dish_actions = [
            "get_all_dishes",
            "add_dish",
            "add_ingredient_to_dish",
            "get_ingredients_for_dish",
            "update_dish",
            "get_dish_by_name",
            "delete_from_id",
        ]
        dispatcher.register_service("dish", self.dish_service, dish_actions)

        sale_actions = ["register", "get_all", "get_summary"]
        dispatcher.register_service("sale", self.sale_service, sale_actions)

        user_actions = ["check_login", "create", "get_role"]
        dispatcher.register_service("user", self.user_service, user_actions)

        return dispatcher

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
                    threading.Thread(
                        target=self._handle_client, args=(conn, addr), daemon=True
                    ).start()
                except Exception as e:
                    logger.error(f"Error accepting connection: {e}")

    def _handle_client(self, conn, addr):
        with conn:
            try:
                buf = b""
                while True:
                    data = conn.recv(4096)
                    if not data:
                        break
                    buf += data
                    while b"\n" in buf:
                        line, buf = buf.split(b"\n", 1)
                        try:
                            req = json.loads(line.decode("utf-8"))
                            resp = self._dispatch(req)
                        except Exception as e:
                            resp = {"id": None, "error": str(e)}
                        resp_bytes = (json.dumps(resp) + "\n").encode("utf-8")
                        conn.sendall(resp_bytes)
            except Exception as e:
                logger.error(f"Client handler error {addr}: {e}")

    def _dispatch(self, req):
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params") or {}
        try:
            if method.startswith("report."):
                return {
                    "id": req_id,
                    "result": self._handle_report(method.split(".", 1)[1], params),
                }
            result = self._dispatcher.handle(method, params)
            return {"id": req_id, "result": result}
        except Exception as e:
            return {"id": req_id, "error": str(e)}

    def _handle_report(self, action, params):
        if action == "summary":
            try:
                # Total sales
                total_sales = self.db.fetchone("SELECT SUM(total) FROM sales")[0] or 0

                # Cost from dishes
                total_cost_dishes = (
                    self.db.fetchone(
                        """
                    SELECT SUM(p.cost_per_unit * di.quantity_needed * s.quantity)
                    FROM sales s
                    JOIN dish_ingredients di ON s.dish_id = di.dish_id
                    JOIN products p ON di.product_id = p.id
                    WHERE s.dish_id IS NOT NULL AND s.dish_id != 0
                """
                    )[0]
                    or 0
                )

                # Cost from direct product sales

                total_cost_products = (
                    self.db.fetchone(
                        """
                    SELECT SUM(p.cost_per_unit * s.quantity)
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.product_id IS NOT NULL
                """
                    )[0]
                    or 0
                )

                total_cost = total_cost_dishes + total_cost_products
                profit = total_sales - total_cost

                return {
                    "total_sales": float(total_sales),
                    "total_cost": float(total_cost),
                    "profit": float(profit),
                }
            except Exception:
                return {"total_sales": 0.0, "total_cost": 0.0, "profit": 0.0}
        raise ValueError("Unknown report action")
