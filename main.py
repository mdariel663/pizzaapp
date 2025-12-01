# ... [todos los imports y definiciones de clases como están] ...

# Configuración DB (server owns DB). Client will use RPC only.
import argparse
import ttkbootstrap as tk
from client.app import PizzeriaApp, run_ui
from client.services.dish_client import DishClient
from client.services.product_client import ProductClient
from client.services.sale_client import SaleClient
from client.services.unit_client import UnitClient
from client.services.user_client import UserClient
from modules.config import get_db_path
from modules.rpc_client import RPCClient
from modules.rpc_server import RPCServer
import utils.safe_message  # noqa: F401
from utils.logger import logger
DB_PATH = get_db_path()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('-p', '--port', type=int, help='Start RPC server only on given port (no UI)')
    args = parser.parse_args()

    if args.port:
        # Modo servidor RPC puro
        rpc_server = RPCServer(DB_PATH, host='127.0.0.1', port=args.port)
        rpc_server.start()
        logger.info(f"RPC-only mode: server started on port {args.port}")
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            rpc_server.stop()
            logger.info("RPC server stopped via KeyboardInterrupt")
    else:
        # Modo normal: servidor + UI
        rpc_server = RPCServer(DB_PATH, host='127.0.0.1', port=6000)
        rpc_server.start()
        logger.info("RPC server started on port 6000")

        # Conectar cliente RPC local
        rpc = RPCClient(host='127.0.0.1', port=6000)

        # Iniciar UI
        try:
            run_ui(rpc)
        except Exception as e:
            logger.exception("Error launching UI {}" .format(e))