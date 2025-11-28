from server.impl.server import RPCServerImpl


class RPCServer(RPCServerImpl):
    """Compatibility wrapper kept in `modules.rpc_server` for existing imports.
    Delegates to `server.impl.server.RPCServerImpl` implementation.
    """
    pass
