# Advanced Workflow: Testing, Debugging, and Iteration

---

## Testing Strategies

### Unit Testing (Test Functions)

```python
# app.py
def add(a, b):
    return a + b

# test_app.py
import unittest
from app import add

class TestMath(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

if __name__ == '__main__':
    unittest.main()
```

### Integration Testing (Test Routes)

```python
def test_home_route():
    app = create_app('testing')
    client = app.test_client()
    
    response = client.get('/')
    assert response.status_code == 200
    assert 'Hello' in response.data.decode()

def test_login_required():
    app = create_app('testing')
    client = app.test_client()
    
    response = client.get('/profile')
    assert response.status_code == 401

def test_login_and_access():
    app = create_app('testing')
    client = app.test_client()
    
    # Login
    response = client.post('/login', data={
        'username': 'alice',
        'password': 'secret'
    })
    assert response.status_code == 302
    
    # Access protected route
    response = client.get('/profile')
    assert response.status_code == 200
```

### Testing with Fixtures (Pytest)

```bash
pip install pytest pytest-flask
```

```python
# conftest.py
import pytest
from app import create_app, db

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

# test_app.py
def test_home(client):
    response = client.get('/')
    assert response.status_code == 200
```

---

## Debugging Techniques

### Using the Debugger

```python
# app.py
import pdb

@app.route('/debug-route')
def debug():
    pdb.set_trace()  # Breaks here in development
    return 'OK'
```

### Using Debug Mode

```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
flask run
```

**Enables:** Auto-reload, interactive debugger, better error pages

### Logging

```python
import logging

app.logger.setLevel(logging.DEBUG)
app.logger.debug('Debug message')
app.logger.info('Info message')
app.logger.error('Error message')

@app.route('/log-test')
def log_test():
    app.logger.info(f'Request: {request.method} {request.path}')
    return 'OK'
```

---

## Performance Profiling

### Profiling Routes

```bash
pip install flask-profiler
```

```python
from flask_profiler import Profiler

profiler = Profiler()
profiler.init_app(app)

@app.route('/slow')
def slow():
    return sum([i**2 for i in range(1_000_000)])

# Visit http://127.0.0.1:5000/flask-profiler/
```

### Finding Bottlenecks

```python
import cProfile
import pstats

@app.route('/profile')
def profile_route():
    profiler = cProfile.Profile()
    profiler.enable()
    
    result = slow_function()
    
    profiler.disable()
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative').print_stats(10)
    
    return result
```

---

## Database Query Debugging

```bash
pip install sqlalchemy
```

```python
from sqlalchemy import event

# Log all SQL queries
@event.listens_for(db.engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    app.logger.debug(f"SQL: {statement} | Params: {parameters}")

# Or use app config
app.config['SQLALCHEMY_ECHO'] = True  # Print all SQL
```

---

## Development Workflow

```
1. Make code change
   
2. Flask auto-reloads (if DEBUG=1)
   
3. Browser refresh (or Ctrl+R)
   
4. See changes immediately
   
5. If error: interactive debugger appears
   - Inspect variables
   - Execute commands
   - Understand failure
```

---

## Environment-Based Configuration

```python
# config.py
class Config:
    DEBUG = False
    TESTING = False
    SQLALCHEMY_ECHO = False

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

class ProductionConfig(Config):
    pass

# app.py
def create_app(env='development'):
    app = Flask(__name__)
    app.config.from_object(f'config.{env.title()}Config')
    return app
```

---

## Deployment Checklist

```
✓ DEBUG = False
✓ SECRET_KEY = (strong random value from environment)
✓ Database pointing to production server
✓ CORS/CSRF protection enabled
✓ SSL/HTTPS configured
✓ Error logging configured
✓ Performance monitoring
✓ Database backups
✓ All tests passing
```

---

**What to read next:** [09-domain-specifics.md](09-domain-specifics.md) — Templates, sessions, and JSON APIs
