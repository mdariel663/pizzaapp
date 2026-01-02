import argparse
import sys
import subprocess
from typing import Optional
from utils.logger import logger


def run_server(
    port: int = 6000, host: str = "127.0.0.1", db_path: Optional[str] = None
):
    cmd = [sys.executable, "-m", "server.main", "--host", host, "--port", str(port)]
    if db_path:
        cmd.extend(["--db", db_path])
    subprocess.run(cmd)


def run_client(host: str = "127.0.0.1", port: int = 6000, local: bool = False):
    cmd = [sys.executable, "-m", "client.main", "--host", host, "--port", str(port)]
    if local:
        cmd.append("--local")
    subprocess.run(cmd)


def main():
    parser = argparse.ArgumentParser(
        description="PizzaApp - Pizzeria Management System"
    )
    subparsers = parser.add_subparsers(dest="mode", help="Mode of operation")

    server_parser = subparsers.add_parser("server", help="Run server only")
    server_parser.add_argument(
        "--host", type=str, default="127.0.0.1", help="Server host"
    )
    server_parser.add_argument("--port", type=int, default=6000, help="Server port")
    server_parser.add_argument("--db", type=str, default=None, help="Database path")

    client_parser = subparsers.add_parser("client", help="Run client only")
    client_parser.add_argument(
        "--host", type=str, default="127.0.0.1", help="Server host"
    )
    client_parser.add_argument("--port", type=int, default=6000, help="Server port")
    client_parser.add_argument(
        "--local", action="store_true", help="Use local transport"
    )

    all_parser = subparsers.add_parser("all", help="Run server and client together")
    all_parser.add_argument("--port", type=int, default=6000, help="Server port")

    parser.add_argument(
        "-p",
        "--port",
        type=int,
        help="Start RPC server only on given port (legacy)",
        default=None,
    )

    args = parser.parse_args()

    if args.mode is None and args.port is not None:
        logger.info(f"Legacy mode: starting server on port {args.port}")
        run_server(port=args.port)
    elif args.mode == "server":
        run_server(host=args.host, port=args.port, db_path=args.db)
    elif args.mode == "client":
        run_client(host=args.host, port=args.port, local=args.local)
    elif args.mode == "all":
        logger.info(f"Running server on port {args.port}")
        run_server(port=args.port)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
