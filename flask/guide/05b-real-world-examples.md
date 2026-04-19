# Real-World Examples: Complete Working Projects

---

## Example 1: Simple Blog with Comments

```
blog/
├── app.py              # Main application
├── models.py           # Database models
├── templates/
│   ├── base.html       # Layout
│   ├── index.html      # Post list
│   ├── post.html       # Single post + comments
│   └── create.html     # New post form
└── requirements.txt
```

```python
# models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), default='Anonymous')
    created_at = db.Column(db.DateTime, default=datetime.now)
    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete')

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), default='Anonymous')
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'))
    created_at = db.Column(db.DateTime, default=datetime.now)

# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Post, Comment

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SECRET_KEY'] = 'dev-key'

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('index.html', posts=posts)

@app.route('/post/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    return render_template('post.html', post=post)

@app.route('/post/<int:id>/comment', methods=['POST'])
def add_comment(id):
    post = Post.query.get_or_404(id)
    comment = Comment(
        text=request.form['text'],
        author=request.form.get('author', 'Anonymous'),
        post_id=post.id
    )
    db.session.add(comment)
    db.session.commit()
    flash('Comment added!')
    return redirect(url_for('view_post', id=post.id))

@app.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        post = Post(
            title=request.form['title'],
            content=request.form['content'],
            author=request.form.get('author', 'Anonymous')
        )
        db.session.add(post)
        db.session.commit()
        flash('Post created!')
        return redirect(url_for('view_post', id=post.id))
    return render_template('create.html')

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Example 2: JSON REST API with Authentication

A complete TODO API with user accounts.

```python
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_httpauth import HTTPBasicAuth
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todos.db'
app.config['SECRET_KEY'] = 'secret'

db = SQLAlchemy(app)
auth = HTTPBasicAuth()

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True)
    password = db.Column(db.String(255))
    todos = db.relationship('Todo', backref='user', lazy=True)
    
    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)
    
    def check_password(self, pwd):
        return check_password_hash(self.password, pwd)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    done = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created = db.Column(db.DateTime, default=datetime.now)

with app.app_context():
    db.create_all()

# Authentication
@auth.verify_password
def verify_password(username, password):
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        return user

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    user = User(username=data['username'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return {'id': user.id}, 201

@app.route('/api/todos', methods=['GET'])
@auth.login_required
def get_todos():
    user = auth.current_user()
    todos = Todo.query.filter_by(user_id=user.id).all()
    return jsonify([{'id': t.id, 'title': t.title, 'done': t.done} for t in todos])

@app.route('/api/todos', methods=['POST'])
@auth.login_required
def create_todo():
    user = auth.current_user()
    data = request.get_json()
    todo = Todo(title=data['title'], user_id=user.id)
    db.session.add(todo)
    db.session.commit()
    return {'id': todo.id}, 201

@app.route('/api/todos/<int:id>', methods=['PUT'])
@auth.login_required
def update_todo(id):
    user = auth.current_user()
    todo = Todo.query.filter_by(id=id, user_id=user.id).first_or_404()
    data = request.get_json()
    todo.done = data.get('done', todo.done)
    db.session.commit()
    return {'id': todo.id, 'done': todo.done}

@app.route('/api/todos/<int:id>', methods=['DELETE'])
@auth.login_required
def delete_todo(id):
    user = auth.current_user()
    todo = Todo.query.filter_by(id=id, user_id=user.id).first_or_404()
    db.session.delete(todo)
    db.session.commit()
    return '', 204

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Example 3: Admin Dashboard with Roles

```python
from functools import wraps
from flask import Flask, render_template, session, redirect, url_for, g, abort

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret'

# Mock users database
USERS = {
    'admin': {'password': 'admin123', 'role': 'admin'},
    'user': {'password': 'user123', 'role': 'user'},
}

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        g.user = session['user']
        g.role = USERS[session['user']]['role']
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session or USERS[session['user']]['role'] != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in USERS and USERS[username]['password'] == password:
            session['user'] = username
            return redirect(url_for('dashboard'))
        return 'Invalid credentials'
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=g.user, role=g.role)

@app.route('/admin')
@admin_required
def admin():
    return render_template('admin.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Common Real-World Extensions

| Use Case | Extension | Code |
|----------|-----------|------|
| ORM | Flask-SQLAlchemy | `db = SQLAlchemy(app)` |
| Database migrations | Flask-Migrate | `Migrate(app, db)` |
| Form validation | Flask-WTF | `@wtf.csrf.protect` |
| API docs | Flasgger | `Swagger(app)` |
| Admin panel | Flask-Admin | `Admin(app, db)` |
| Background tasks | Celery | `celery = Celery(app)` |
| Caching | Flask-Caching | `Cache(app)` |
| Login | Flask-Login | `LoginManager(app)` |

---

**What to read next:** [06-key-mechanisms.md](06-key-mechanisms.md) — Deep dive into Flask's context system
