from typing import Any, Dict, Optional


class LocalTransport:
    """Transport adapter that exposes an RPC-like `call` API but dispatches
    to local service implementations.

    Usage:
      transport = LocalTransport({
          'product': product_service_impl,
          'user': user_service_impl,
          ...
      })
      transport.call('product.add', {'name': 'tomato', 'quantity': 1})
    """

    def __init__(self, services: Optional[Dict[str, Any]] = None):
        self._services = services or {}

    def register(self, name: str, service: Any) -> None:
        self._services[name] = service

    def call(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Call a method in the form 'service.method'.

        If params is None, no parameters are passed. If params is a dict and the
        target method expects positional args, we try to call with keyword args.
        """
        service_name, _, action = method.partition('.')
        svc = self._services.get(service_name)
        if svc is None:
            raise ValueError(f"Local service '{service_name}' not registered")

        # prefer a direct attribute on the service
        func = getattr(svc, action, None)
        if func is None:
            raise ValueError(f"Service '{service_name}' has no action '{action}'")

        params = params or {}
        if isinstance(params, dict):
            return func(**params)  # type: ignore[arg-type]
        # fallback for positional parameters (list/tuple)
        if isinstance(params, (list, tuple)):
            return func(*params)

        # single value
        return func(params)

    # Simple helpers to mimic network send/receive used in tests
    def send_data(self, data: Any) -> bool:
        # Store last sent payload and return True to indicate success
        self._last_sent = data
        return True

    def receive_data(self) -> Any:
        # Return last sent payload if available, otherwise an empty dict
        return getattr(self, '_last_sent', {})
