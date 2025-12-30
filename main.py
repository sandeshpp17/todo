# app.py
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# SQLAlchemy 2.0 style base class
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)

# Todo Model
class Todo(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(db.String(200), nullable=False)
    description: Mapped[str] = mapped_column(db.String(500), nullable=True)
    complete: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    def __repr__(self):
        return f'<Todo {self.title}>'

# Routes
@app.route('/')
def index():
    incomplete = db.session.query(Todo).filter_by(complete=False).all()
    complete = db.session.query(Todo).filter_by(complete=True).all()
    return render_template('index.html', incomplete=incomplete, complete=complete)

@app.route('/add', methods=['POST'])
def add():
    title = request.form.get('title')
    description = request.form.get('description', '')
    
    if title:
        new_todo = Todo(title=title, description=description, complete=False)
        db.session.add(new_todo)
        db.session.commit()
    
    return redirect(url_for('index'))

@app.route('/complete/<int:id>')
def complete(id):
    todo = db.session.get(Todo, id)
    if todo:
        todo.complete = True
        db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    todo = db.session.get(Todo, id)
    if todo:
        db.session.delete(todo)
        db.session.commit()
    return redirect(url_for('index'))

@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    todo = db.session.get(Todo, id)
    if todo:
        todo.title = request.form.get('title', todo.title)
        todo.description = request.form.get('description', todo.description)
        db.session.commit()
    return redirect(url_for('index'))

# API endpoints (optional REST API)
@app.route('/api/todos', methods=['GET'])
def api_get_todos():
    todos = db.session.query(Todo).all()
    return jsonify([{
        'id': todo.id,
        'title': todo.title,
        'description': todo.description,
        'complete': todo.complete,
        'created_at': todo.created_at.isoformat()
    } for todo in todos])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host="0.0.0.0")

