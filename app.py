from flask import Flask
from flask_login import LoginManager
from flask_socketio import SocketIO
from dotenv import load_dotenv
import os

from database import db, migrate
from auth import auth_bp
from api import api_bp
from panel import panel_bp

socketio = SocketIO()


def create_app():
    load_dotenv()
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://localhost/pterocopypanel')
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'change-me')
    db.init_app(app)
    migrate.init_app(app, db)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)
    # register user loader inside the app factory to avoid import cycles
    @login_manager.user_loader
    def load_user(user_id):
        from models import User
        try:
            return User.query.get(int(user_id))
        except Exception:
            return None

    app.register_blueprint(auth_bp)
    app.register_blueprint(panel_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    socketio.init_app(app, async_mode=os.getenv('ASYNC_MODE', 'eventlet'))

    return app


if __name__ == '__main__':
    app = create_app()
    socketio.run(app, host='0.0.0.0', port=int(os.getenv('PORT', 8000)), debug=os.getenv('FLASK_DEBUG', 'false').lower() == 'true')
