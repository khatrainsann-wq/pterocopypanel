from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from pathlib import Path
from uuid import uuid4

from database import db
from models import Server, ActivityLog
from minecraft_manager import MinecraftManager
from docker_manager import DockerManager
from file_manager import FileManager

panel_bp = Blueprint('panel', __name__, template_folder='templates')

minecraft_manager = MinecraftManager()
docker_manager = DockerManager()
file_manager = FileManager()


def log_activity(action, server_id=None, details=None):
    """Log user activity."""
    log = ActivityLog(user_id=current_user.id, server_id=server_id, action=action, details=details)
    db.session.add(log)
    db.session.commit()


@panel_bp.route('/dashboard')
@login_required
def dashboard():
    servers = Server.query.filter_by(owner_id=current_user.id).all()
    return render_template('dashboard.html', servers=servers)


@panel_bp.route('/server/create', methods=['GET', 'POST'])
@login_required
def create_server():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        port = request.form.get('port', '25565').strip()
        ram_mb = request.form.get('ram_mb', '1024').strip()
        jar_file = request.files.get('jar')

        if not name or not port or not ram_mb or not jar_file:
            flash('Name, port, RAM, and a server JAR file are required.', 'warning')
            return redirect(url_for('panel.create_server'))

        if not jar_file.filename.lower().endswith('.jar'):
            flash('Uploaded file must be a .jar file.', 'warning')
            return redirect(url_for('panel.create_server'))

        try:
            port = int(port)
            ram_mb = int(ram_mb)
        except ValueError:
            flash('Port and RAM values must be integers.', 'warning')
            return redirect(url_for('panel.create_server'))

        jar_filename = secure_filename(jar_file.filename)
        dest_path = Path('jars') / jar_filename
        jar_path = file_manager.save_uploaded(jar_file, dest_path)

        server_uuid = uuid4().hex
        server_dir = minecraft_manager.create_server(
            uuid=server_uuid,
            owner=current_user.username,
            jar_filename=jar_path,
            port=port,
            ram_mb=ram_mb,
        )

        # Create Docker container
        docker_id = docker_manager.create_minecraft_container(
            server_uuid=server_uuid,
            server_path=server_dir,
            port=port,
            ram_mb=ram_mb,
        )

        server = Server(
            owner_id=current_user.id,
            name=name,
            uuid=server_uuid,
            port=port,
            ram_mb=ram_mb,
            server_path=server_dir,
            docker_id=docker_id,
            status='stopped',
        )
        db.session.add(server)
        db.session.commit()

        log_activity('Created server', server_id=server.id, details=f'Port: {port}, RAM: {ram_mb}MB')

        flash(f'Server "{name}" created successfully.', 'success')
        return redirect(url_for('panel.server_details', server_id=server.id))

    return render_template('create_server.html')


@panel_bp.route('/server/<int:server_id>')
@login_required
def server_details(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('panel.dashboard'))
    return render_template('server_details.html', server=server)


@panel_bp.route('/server/<int:server_id>/start', methods=['POST'])
@login_required
def start_server(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    if server.docker_id:
        if docker_manager.start_container(server.docker_id):
            server.status = 'running'
            db.session.commit()
            log_activity('Started server', server_id=server.id)
            return jsonify({'status': 'success', 'message': 'Server starting...'})
    return jsonify({'status': 'error', 'message': 'Could not start server'}), 500


@panel_bp.route('/server/<int:server_id>/stop', methods=['POST'])
@login_required
def stop_server(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    if server.docker_id:
        if docker_manager.stop_container(server.docker_id):
            server.status = 'stopped'
            db.session.commit()
            log_activity('Stopped server', server_id=server.id)
            return jsonify({'status': 'success', 'message': 'Server stopping...'})
    return jsonify({'status': 'error', 'message': 'Could not stop server'}), 500


@panel_bp.route('/server/<int:server_id>/delete', methods=['POST'])
@login_required
def delete_server(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('panel.dashboard'))

    if server.docker_id:
        docker_manager.stop_container(server.docker_id)
        docker_manager.remove_container(server.docker_id, force=True)

    log_activity('Deleted server', server_id=server.id)
    db.session.delete(server)
    db.session.commit()

    flash(f'Server "{server.name}" deleted.', 'success')
    return redirect(url_for('panel.dashboard'))


@panel_bp.route('/server/<int:server_id>/console')
@login_required
def server_console(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('panel.dashboard'))
    return render_template('server_console.html', server=server)


@panel_bp.route('/server/<int:server_id>/logs')
@login_required
def server_logs(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('panel.dashboard'))

    logs = []
    if server.docker_id:
        logs = docker_manager.get_container_logs(server.docker_id, tail=500)

    return render_template('server_logs.html', server=server, logs=logs)


@panel_bp.route('/server/<int:server_id>/files')
@login_required
def server_files(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('panel.dashboard'))

    folder = request.args.get('folder', '').strip('/')
    files = file_manager.list_files(server.server_path, folder) if server.server_path else []

    return render_template('server_files.html', server=server, files=files, folder=folder)


@panel_bp.route('/server/<int:server_id>/file/view')
@login_required
def view_file(server_id):
    server = Server.query.get_or_404(server_id)
    if server.owner_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('panel.dashboard'))

    file_path = request.args.get('path', '').strip('/')
    if not file_path:
        flash('File path required.', 'warning')
        return redirect(url_for('panel.server_files', server_id=server_id))

    content = file_manager.read_file(server.server_path, file_path, max_lines=500) if server.server_path else None
    if content is None:
        flash('File not found or is a directory.', 'warning')
        return redirect(url_for('panel.server_files', server_id=server_id))

    return render_template('view_file.html', server=server, file_path=file_path, content=content)
