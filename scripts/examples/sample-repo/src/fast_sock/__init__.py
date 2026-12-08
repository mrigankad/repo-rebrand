FAST_SOCK_DEBUG = False

class FastSockServer:
    """Server for the fast-sock protocol."""
    def start(self, port=8080):
        return f"fast_sock listening on {port}"
