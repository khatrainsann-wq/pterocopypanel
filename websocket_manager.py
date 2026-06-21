from flask_socketio import emit


class WebsocketManager:
    socketio = None

    @classmethod
    def init_app(cls, socketio):
        cls.socketio = socketio

        @socketio.on('connect')
        def _handle_connect():
            emit('connected', {'msg': 'connected'})
