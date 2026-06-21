from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from pathlib import Path
from uuid import uuid4

from database import db
from models import Server
from minecraft_manager import MinecraftManager
from file_manager import FileManager

api_bp = Blueprint('api', __name__)
minecraft_manager = MinecraftManager()
file_manager = FileManager()


@api_bp.route('/status')
def status():
    return jsonify({'status': 'ok'})


@api_bp.route('/servers', methods=['POST'])
@login_required
def create_server_api():
    payload = request.form or request.json or {}
    name = payload.get('name')
    port = payload.get('port')
    ram_mb = payload.get('ram_mb')
    jar = request.files.get('jar')

    if not name or not port or not ram_mb or not jar:
        return jsonify({'error': 'name, port, ram_mb, and jar are required'}), 400

    if not jar.filename.lower().endswith('.jar'):
        return jsonify({'error': 'Uploaded file must be a .jar'}), 400

    try:
        port = int(port)
        ram_mb = int(ram_mb)
    except ValueError:
        return jsonify({'error': 'port and ram_mb must be integers'}), 400

    jar_filename = secure_filename(jar.filename)
    dest_path = Path('jars') / jar_filename
    jar_path = file_manager.save_uploaded(jar, dest_path)

    server_uuid = uuid4().hex
    minecraft_manager.create_server(
        uuid=server_uuid,
        owner=current_user.username,
        jar_filename=jar_path,
        port=port,
        ram_mb=ram_mb,
    )

    server = Server(owner_id=current_user.id, name=name, uuid=server_uuid, port=port, ram_mb=ram_mb)
    db.session.add(server)
    db.session.commit()

    return jsonify({'server_id': server.id, 'uuid': server_uuid, 'name': name}), 201
