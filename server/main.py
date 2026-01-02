import argparse
from typing import Optional
from utils.logger import logger
from modules.config import get_db_path
from server.impl.server import RPCServerImpl


def create_server(
    host: str = "127.0.0.1", port: int = 6000, db_path: Optional[str] = None
) -> RPCServerImpl:
    if db_path is None:
        db_path = get_db_path()
    return RPCServerImpl(db_path, host=host, port=port)


def main():
    parser = argparse.ArgumentParser(description="PizzaApp Server")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--port", type=int, default=6000, help="Port to listen on")
    parser.add_argument(
        "--db", type=str, default=None, help="Database path (default: from config)"
    )
    args = parser.parse_args()

    server = create_server(host=args.host, port=args.port, db_path=args.db)
    server.start()
    logger.info(f"Server started on {args.host}:{args.port}")

    try:
        import time

        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        server.stop()
        logger.info("Server stopped")


if __name__ == "__main__":
    main()
