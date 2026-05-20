from flask import Flask, jsonify, request, render_template, g
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("todos.db")

def get_db():
    db = getattr(g, "_db", None)
    if db is None:
        db = g._db = sqlite3.connect(str(DB_PATH))
        db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    db.commit()

app = Flask(__name__, static_folder='static', template_folder='templates')

@app.before_request
def before_request():
    get_db()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_db", None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    init_db()
    return render_template('index.html')

@app.route('/api/todos', methods=['GET', 'POST'])
def todos():
    db = get_db()
    if request.method == 'GET':
        cur = db.execute('SELECT id, title, completed FROM todos ORDER BY id DESC')
        rows = cur.fetchall()
        items = [dict(id=r['id'], title=r['title'], completed=bool(r['completed'])) for r in rows]
        return jsonify(items)

    data = request.get_json() or {}
    title = data.get('title', '').strip()
    if not title:
        return jsonify({'error': 'title required'}), 400
    cur = db.execute('INSERT INTO todos (title, completed) VALUES (?, ?)', (title, 0))
    db.commit()
    todo_id = cur.lastrowid
    return jsonify({'id': todo_id, 'title': title, 'completed': False}), 201

@app.route('/api/todos/<int:todo_id>', methods=['PUT', 'DELETE'])
def todo_item(todo_id):
    db = get_db()
    if request.method == 'DELETE':
        db.execute('DELETE FROM todos WHERE id=?', (todo_id,))
        db.commit()
        return '', 204

    data = request.get_json() or {}
    title = data.get('title')
    completed = data.get('completed')
    if title is None and completed is None:
        return jsonify({'error': 'nothing to update'}), 400
    if title is not None and completed is not None:
        db.execute('UPDATE todos SET title=?, completed=? WHERE id=?', (title, int(bool(completed)), todo_id))
    elif title is not None:
        db.execute('UPDATE todos SET title=? WHERE id=?', (title, todo_id))
    else:
        db.execute('UPDATE todos SET completed=? WHERE id=?', (int(bool(completed)), todo_id))
    db.commit()
    cur = db.execute('SELECT id, title, completed FROM todos WHERE id=?', (todo_id,))
    r = cur.fetchone()
    if r is None:
        return jsonify({'error': 'not found'}), 404
    return jsonify(dict(id=r['id'], title=r['title'], completed=bool(r['completed'])))

if __name__ == '__main__':
    app.run(debug=True)
