# Advanced Topics: Async Views, Streaming, Middleware, and Deployment

---

## Async/Await Views (Flask 2.0+)

```python
import asyncio

@app.route('/async')
async def async_view():
    # Can use async operations
    result = await fetch_data()
    return {'data': result}

async def fetch_data():
    # Simulated async operation
    await asyncio.sleep(1)
    return 'Async data'
```

**Requirements:**
- Flask 2.0+
- Python 3.7+
- Run with: `gunicorn -w 1 -k uvicorn.workers.UvicornWorker app:app` (ASGI)

---

## Streaming Large Responses

```python
from flask import stream_with_context, request

@app.route('/large-file')
def download_large_file():
    def generate():
        for i in range(1000000):
            yield f"Line {i}
"
    
    return stream_with_context(generate()), 200, {
        'Content-Type': 'text/plain',
        'Content-Disposition': 'attachment; filename="large.txt"',
    }

@app.route('/csv')
def csv_export():
    def generate_csv():
        yield "id,name,email
"
        for user in User.query.all():
            yield f"{user.id},{user.name},{user.email}
"
    
    return generate_csv(), 200, {
        'Content-Type': 'text/csv',
        'Content-Disposition': 'attachment; filename="users.csv"',
    }
```

---

## WSGI Middleware

Add middleware to your Flask app:

```python
from werkzeug.middleware.gzip import GZIPMiddleware

app = Flask(__name__)
app.wsgi_app = GZIPMiddleware(app.wsgi_app)

# Or add multiple
app.wsgi_app = MiddlewareA(MiddlewareB(MiddlewareC(app.wsgi_app)))
```

**Common Middleware:**
- `GZIPMiddleware` — Compress responses
- `ProxyFix` — Trust proxy headers (for Nginx/Apache)
- `MiniProfiler` — Request profiling

---

## Application Factory Pattern (Revisited)

```python
def create_app(config_name='development'):
    app = Flask(__name__)
    
    # Load config
    if config_name == 'testing':
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    else:
        app.config.from_object('config.%sConfig' % config_name.title())
    
    # Initialize extensions
    db.init_app(app)
    cache.init_app(app)
    
    # Register blueprints
    from .auth import auth_bp
    from .api import api_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # CLI commands
    @app.cli.command()
    def init_db():
        db.create_all()
    
    return app
```

---

## Custom Error Pages

```python
@app.errorhandler(404)
def not_found(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(error):
    app.logger.error(error)
    return render_template('errors/500.html'), 500
```

```html
<!-- templates/errors/404.html -->
{% extends "base.html" %}
{% block content %}
    <h1>Page Not Found</h1>
    <a href="/">Go Home</a>
{% endblock %}
```

---

## Production Deployment

### With Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 127.0.0.1:8000 app:app
```

### With Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name example.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Systemd Service

```ini
[Unit]
Description=Flask App
After=network.target

[Service]
User=www-data
WorkingDirectory=/app
ExecStart=/app/venv/bin/gunicorn -w 4 app:app

[Install]
WantedBy=multi-user.target
```

---

## Config Management

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DEBUG = False
    SQLALCHEMY_ECHO = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev')
    DATABASE_URL = os.environ.get('DATABASE_URL')

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    pass

app = Flask(__name__)
app.config.from_object(os.environ.get('FLASK_ENV', 'development').title() + 'Config')
```

---

**What to read next:** [11-reference-card.md](11-reference-card.md) — Quick lookup reference
