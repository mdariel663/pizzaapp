from abc import ABC, abstractmethod


class ServerInterface(ABC):
    @abstractmethod
    def start(self):
        """Start the server (non-blocking). Returns the thread or object managing the running server."""
        raise NotImplementedError()

    @abstractmethod
    def stop(self):
        """Stop the server gracefully."""
        raise NotImplementedError()
