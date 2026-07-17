import socketio

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins = [
        # "http://localhost:3000",
        # "https://sparkmeet.workobservers.com"
        "*"
    ]
)

socket_app = socketio.ASGIApp(
    socketio_server = sio
)

rooms = {}