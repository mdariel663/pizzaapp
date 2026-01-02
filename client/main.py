import argparse
from utils.logger import logger
from modules.rpc_client import RPCClient
from client.app import run_ui


def main():
    parser = argparse.ArgumentParser(description="PizzaApp Client")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Server host")
    parser.add_argument("--port", type=int, default=6000, help="Server port")
    parser.add_argument(
        "--local", action="store_true", help="Use local transport for testing"
    )
    args = parser.parse_args()

    if args.local:
        from client.app import _build_local_clients

        product_model, unit_model, dish_model, sale_model, user_model = (
            _build_local_clients()
        )
        logger.info("Running with LocalTransport (in-memory DB)")
    else:
        rpc = RPCClient(host=args.host, port=args.port)
        logger.info(f"Connecting to server at {args.host}:{args.port}")
        run_ui(rpc)


if __name__ == "__main__":
    main()
