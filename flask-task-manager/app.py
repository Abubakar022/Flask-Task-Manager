from flask import Flask, render_template, request, redirect, url_for, jsonify, abort
from config import Config
from models import db, Task
from forms import TaskForm

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    # Web UI: list & add
    @app.route('/', methods=['GET', 'POST'])
    def index():
        form = TaskForm()
        if form.validate_on_submit():
            title = form.title.data.strip()
            if title:
                task = Task(title=title)
                db.session.add(task)
                db.session.commit()
                return redirect(url_for('index'))

        tasks = Task.query.order_by(Task.id.desc()).all()
        return render_template('index.html', tasks=tasks, form=form)

    # Web UI: mark complete
    @app.route('/complete/<int:task_id>', methods=['POST'])
    def complete_task(task_id):
        task = Task.query.get_or_404(task_id)
        task.completed = True
        db.session.commit()
        return redirect(url_for('index'))

    # Web UI: delete
    @app.route('/delete/<int:task_id>', methods=['POST'])
    def delete_task(task_id):
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        return redirect(url_for('index'))

    # API: create
    @app.route('/api/tasks', methods=['POST'])
    def api_create_task():
        data = request.get_json() or {}
        title = data.get('title')
        if not title:
            return jsonify({'error': 'title is required'}), 400
        task = Task(title=title)
        db.session.add(task)
        db.session.commit()
        return jsonify(task.to_dict()), 201

    # API: list
    @app.route('/api/tasks', methods=['GET'])
    def api_list_tasks():
        tasks = Task.query.order_by(Task.id.desc()).all()
        return jsonify([task.to_dict() for task in tasks])

    # API: update
    @app.route('/api/tasks/<int:task_id>', methods=['PUT'])
    def api_update_task(task_id):
        task = Task.query.get_or_404(task_id)
        data = request.get_json() or {}
        if 'completed' in data:
            task.completed = bool(data['completed'])
        if 'title' in data:
            task.title = data['title']
        db.session.commit()
        return jsonify(task.to_dict())

    # API: delete
    @app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
    def api_delete_task(task_id):
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        return '', 204

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)