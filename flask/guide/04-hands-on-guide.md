# Hands-On Guide: Build Your First Flask App in 4 Minutes

Choose your path:

---

## Path 1: Hello World (Simplest)

**Goal:** One route, no external dependencies  
**Time:** 2 minutes

```bash
mkdir hello-flask && cd hello-flask
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install flask
```

```python
# app.py
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return {'message': 'Hello, World!'}

if __name__ == '__main__':
    app.run(debug=True)
```

```bash
python app.py
# Visit http://127.0.0.1:5000/
```

---

## Path 2: URL Parameters & Templates (Useful)

**Goal:** Dynamic routes + HTML rendering  
**Time:** 4 minutes

```bash
# Same setup as Path 1, but create templates/
mkdir templates
```

```python
# app.py
from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/user/<name>')
def user(name):
    return render_template('user.html', name=name)

if __name__ == '__main__':
    app.run(debug=True)
```

```html
<!-- templates/home.html -->
<!DOCTYPE html>
<h1>Welcome</h1>
<a href="/user/alice">View Alice's profile</a>
```

```html
<!-- templates/user.html -->
<!DOCTYPE html>
<h1>Profile: {{ name }}</h1>
<p>Welcome, {{ name | upper }}!</p>
```

**Test:**
- http://127.0.0.1:5000/ → Shows "Welcome"
- http://127.0.0.1:5000/user/alice → Shows "ALICE"

---

## Path 3: Form Handling & Database (Real Apps)

**Goal:** User input + SQLite storage  
**Time:** 8 minutes

```bash
pip install flask-sqlalchemy
```

```python
# app.py
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SECRET_KEY'] = 'dev'

db = SQLAlchemy(app)

# Model
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)

# Create tables
with app.app_context():
    db.create_all()

@app.route('/')
def list_posts():
    posts = Post.query.all()
    return render_template('list.html', posts=posts)

@app.route('/create', methods=['GET', 'POST'])
def create_post():
    if request.method == 'POST':
        post = Post(
            title=request.form['title'],
            content=request.form['content']
        )
        db.session.add(post)
        db.session.commit()
        return redirect(url_for('list_posts'))
    return render_template('create.html')

@app.route('/post/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    return render_template('view.html', post=post)

if __name__ == '__main__':
    app.run(debug=True)
```

```html
<!-- templates/list.html -->
<!DOCTYPE html>
<h1>Posts</h1>
<a href="/create">New Post</a>
{% for post in posts %}
    <div>
        <h2><a href="/post/{{ post.id }}">{{ post.title }}</a></h2>
        <p>{{ post.content[:50] }}...</p>
    </div>
{% endfor %}
```

```html
<!-- templates/create.html -->
<!DOCTYPE html>
<h1>New Post</h1>
<form method="post">
    <input type="text" name="title" required>
    <textarea name="content" required></textarea>
    <button type="submit">Create</button>
</form>
```

```html
<!-- templates/view.html -->
<!DOCTYPE html>
<h1>{{ post.title }}</h1>
<p>{{ post.content }}</p>
<a href="/">Back</a>
```

**Test:**
1. http://127.0.0.1:5000/ → Empty list
2. Click "New Post", fill form, submit
3. Post appears in list
4. Click post to view

---

## Path 4: REST API with JSON (Modern)

**Goal:** JSON endpoints for a mobile/SPA client  
**Time:** 6 minutes

```python
# app.py
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///api.db'
db = SQLAlchemy(app)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    price = db.Column(db.Float)

with app.app_context():
    db.create_all()

# GET /items → list all
@app.route('/api/items', methods=['GET'])
def list_items():
    items = Item.query.all()
    return jsonify([{'id': i.id, 'name': i.name, 'price': i.price} for i in items])

# POST /items → create
@app.route('/api/items', methods=['POST'])
def create_item():
    data = request.get_json()
    item = Item(name=data['name'], price=data['price'])
    db.session.add(item)
    db.session.commit()
    return jsonify({'id': item.id}), 201

# GET /items/<id> → read one
@app.route('/api/items/<int:id>')
def get_item(id):
    item = Item.query.get_or_404(id)
    return jsonify({'id': item.id, 'name': item.name, 'price': item.price})

# PUT /items/<id> → update
@app.route('/api/items/<int:id>', methods=['PUT'])
def update_item(id):
    item = Item.query.get_or_404(id)
    data = request.get_json()
    item.name = data.get('name', item.name)
    item.price = data.get('price', item.price)
    db.session.commit()
    return jsonify({'id': item.id})

# DELETE /items/<id> → delete
@app.route('/api/items/<int:id>', methods=['DELETE'])
def delete_item(id):
    item = Item.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return '', 204

if __name__ == '__main__':
    app.run(debug=True)
```

**Test with curl:**
```bash
# Create
curl -X POST http://127.0.0.1:5000/api/items \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999}'

# List
curl http://127.0.0.1:5000/api/items

# Update
curl -X PUT http://127.0.0.1:5000/api/items/1 \
  -H "Content-Type: application/json" \
  -d '{"price": 899}'

# Delete
curl -X DELETE http://127.0.0.1:5000/api/items/1
```

---

**What to read next:** [05-patterns-catalog.md](05-patterns-catalog.md) — Reusable architectural patterns
