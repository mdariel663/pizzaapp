import socket
import json
import threading
import uuid
from utils.logger import logger


class RPCClient:
    def __init__(self, host='127.0.0.1', port=6000, timeout=10.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self._lock = threading.Lock()
        self._sock = None
        self._resp_buf = b''

    def _connect(self):
        if self._sock:
            return
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        logger.debug(f"Connecting to RPC server at {self.host}:{self.port}")
        s.settimeout(self.timeout)
        s.connect((self.host, self.port))
        self._sock = s

    def call(self, method, params=None):
        params = params or {}
        self._connect()
        req = {'id': str(uuid.uuid4()), 'method': method, 'params': params}
        data = (json.dumps(req) + '\n').encode('utf-8')
        with self._lock:
            try:
                self._sock.sendall(data)
                # read until newline
                while True:
                    chunk = self._sock.recv(4096)
                    if not chunk:
                        raise ConnectionError('Connection closed')
                    self._resp_buf += chunk
                    if b"\n" in self._resp_buf:
                        line, self._resp_buf = self._resp_buf.split(b"\n", 1)
                        resp = json.loads(line.decode('utf-8'))
                        if resp.get('id') == req['id']:
                            if 'error' in resp:
                                raise RuntimeError(resp['error'])
                            return resp.get('result')
            except Exception as e:
                logger.error(f"RPC call error for {method}: {e}")
                # drop socket to force reconnect next time
                try:
                    self._sock.close()
                except Exception:
                    pass
                self._sock = None
                raise
