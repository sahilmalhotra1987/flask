# Domain-Specifics: Templates, Sessions, JSON APIs

---

## Jinja2 Template System

Flask uses **Jinja2** for HTML templating:

```html
<!-- templates/users.html -->
<!DOCTYPE html>
<body>
    <h1>Users</h1>
    
    <!-- Variables -->
    <p>Welcome {{ user.name }}!</p>
    
    <!-- Filters -->
    <p>{{ message | upper }}</p>
    <p>Joined: {{ user.created_at | strftime('%Y-%m-%d') }}</p>
    
    <!-- Conditionals -->
    {% if user.is_admin %}
        <p>Admin panel</p>
    {% endif %}
    
    <!-- Loops -->
    <ul>
    {% for item in items %}
        <li>{{ item.name }} (${{ item.price }})</li>
    {% endfor %}
    </ul>
    
    <!-- Template inheritance -->
    {% extends "base.html" %}
    
    <!-- Includes -->
    {% include "partials/sidebar.html" %}
    
    <!-- Macros (reusable templates) -->
    {% macro render_user(user) %}
        <div class="user">{{ user.name }}</div>
    {% endmacro %}
</body>
```

**Common Filters:**
- `{{ text | upper }}` → uppercase
- `{{ text | lower }}` → lowercase
- `{{ list | length }}` → list length
- `{{ date | strftime('%Y-%m-%d') }}` → format date
- `{{ json_obj | tojson }}` → convert to JSON

---

## Session Management Best Practices

```python
# Secure session configuration
app.config.update(
    SESSION_COOKIE_SECURE=True,      # HTTPS only
    SESSION_COOKIE_HTTPONLY=True,    # No JavaScript access
    SESSION_COOKIE_SAMESITE='Lax',   # CSRF protection
    PERMANENT_SESSION_LIFETIME=3600,  # 1 hour
)

@app.route('/login', methods=['POST'])
def login():
    user = verify_credentials(request.form)
    if user:
        session.permanent = True  # Respect PERMANENT_SESSION_LIFETIME
        session['user_id'] = user.id
        session['user_role'] = user.role
    return redirect('/')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        abort(401)
    
    user_id = session['user_id']
    user_role = session.get('user_role', 'user')  # Default
    return render_template('profile.html', user_id=user_id, role=user_role)
```

---

## Building JSON APIs

### Basic CRUD API

```python
from flask import jsonify, request

@app.route('/api/posts', methods=['GET'])
def list_posts():
    posts = Post.query.all()
    return jsonify([p.to_dict() for p in posts])

@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    post = Post(
        title=data.get('title'),
        content=data.get('content'),
    )
    db.session.add(post)
    db.session.commit()
    return jsonify(post.to_dict()), 201

@app.route('/api/posts/<int:id>', methods=['GET'])
def get_post(id):
    post = Post.query.get_or_404(id)
    return jsonify(post.to_dict())

@app.route('/api/posts/<int:id>', methods=['PUT'])
def update_post(id):
    post = Post.query.get_or_404(id)
    data = request.get_json()
    post.title = data.get('title', post.title)
    post.content = data.get('content', post.content)
    db.session.commit()
    return jsonify(post.to_dict())

@app.route('/api/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    return '', 204
```

### Pagination

```python
@app.route('/api/posts')
def list_posts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    paginated = Post.query.paginate(page=page, per_page=per_page)
    
    return jsonify({
        'items': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
    })
```

### Error Responses

```python
@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    app.logger.error(error)
    return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    
    # Validate
    if not data.get('username'):
        return jsonify({'error': 'Username required'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username taken'}), 409
    
    user = User(username=data['username'])
    db.session.add(user)
    db.session.commit()
    
    return jsonify(user.to_dict()), 201
```

---

## Content Negotiation

Serve HTML or JSON based on request:

```python
from flask import request

@app.route('/posts')
def posts():
    posts = Post.query.all()
    
    # Check Accept header
    if request.accept_mimetypes.get('application/json'):
        return jsonify([p.to_dict() for p in posts])
    
    return render_template('posts.html', posts=posts)
```

---

**What to read next:** [10-advanced-topics.md](10-advanced-topics.md) — Async, streaming, WSGI middleware
