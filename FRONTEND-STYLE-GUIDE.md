# Frontend Style Guide

Extracted from Jinja2 templates and static files found under `flask/`. Every example below comes verbatim from those files.

---

## Overview of Frontend Files Found

```
flask/examples/tutorial/flaskr/templates/base.html
flask/examples/tutorial/flaskr/templates/blog/index.html
flask/examples/tutorial/flaskr/templates/blog/create.html
flask/examples/tutorial/flaskr/templates/blog/update.html
flask/examples/tutorial/flaskr/templates/auth/login.html
flask/examples/tutorial/flaskr/templates/auth/register.html
flask/examples/javascript/js_example/templates/base.html
flask/examples/javascript/js_example/templates/fetch.html
flask/examples/javascript/js_example/templates/xhr.html
flask/examples/javascript/js_example/templates/jquery.html
flask/examples/celery/src/task_app/templates/index.html
flask/tests/templates/_macro.html
flask/tests/templates/context_template.html
flask/tests/templates/simple_template.html
flask/tests/templates/escaping_template.html
flask/tests/templates/template_filter.html
flask/tests/templates/template_test.html
flask/tests/test_apps/blueprintapp/apps/admin/templates/admin/index.html
flask/tests/test_apps/blueprintapp/apps/frontend/templates/frontend/index.html

Static files:
flask/examples/tutorial/flaskr/static/style.css
flask/tests/test_apps/blueprintapp/apps/admin/static/css/test.css
```

No standalone `.js` files exist. JavaScript appears only inline inside `<script>` blocks within templates. No `.jinja` or `.jinja2` extension files exist; all templates use `.html`.

---

## 1. Template Structure

### Base template name and location

Each example application places its base template at:

```
<app>/templates/base.html
```

- Tutorial app: `flask/examples/tutorial/flaskr/templates/base.html`
- JavaScript app: `flask/examples/javascript/js_example/templates/base.html`

### Base template contents (tutorial app — `base.html`)

```html
<!doctype html>
<title>{% block title %}{% endblock %} - Flaskr</title>
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
<nav>
  <h1><a href="{{ url_for('index') }}">Flaskr</a></h1>
  <ul>
    {% if g.user %}
      <li><span>{{ g.user['username'] }}</span>
      <li><a href="{{ url_for('auth.logout') }}">Log Out</a>
    {% else %}
      <li><a href="{{ url_for('auth.register') }}">Register</a>
      <li><a href="{{ url_for('auth.login') }}">Log In</a>
    {% endif %}
  </ul>
</nav>
<section class="content">
  <header>
    {% block header %}{% endblock %}
  </header>
  {% for message in get_flashed_messages() %}
    <div class="flash">{{ message }}</div>
  {% endfor %}
  {% block content %}{% endblock %}
</section>
```

### `{% extends %}` pattern — relative name (string literal without leading slash)

```html
<!-- flask/examples/tutorial/flaskr/templates/blog/index.html -->
{% extends 'base.html' %}
```

```html
<!-- flask/examples/javascript/js_example/templates/fetch.html -->
{% extends 'base.html' %}
```

### `{% block %}` naming conventions — lowercase single words: `title`, `header`, `content`, `intro`, `script`

```html
{% block title %}{% endblock %}
{% block header %}{% endblock %}
{% block content %}{% endblock %}
{% block intro %}{% endblock %}
{% block script %}{% endblock %}
```

### Full template inheritance example

```html
<!-- flask/examples/tutorial/flaskr/templates/auth/login.html -->
{% extends 'base.html' %}

{% block header %}
  <h1>{% block title %}Log In{% endblock %}</h1>
{% endblock %}

{% block content %}
  <form method="post">
    <label for="username">Username</label>
    <input name="username" id="username" required>
    <label for="password">Password</label>
    <input type="password" name="password" id="password" required>
    <input type="submit" value="Log In">
  </form>
{% endblock %}
```

Note: blocks can be nested — `{% block title %}` is placed inside `{% block header %}` to set both simultaneously.

### Blueprint template namespacing — templates for a blueprint are stored inside a subdirectory matching the blueprint name

```
flask/tests/test_apps/blueprintapp/apps/admin/templates/admin/index.html
flask/tests/test_apps/blueprintapp/apps/frontend/templates/frontend/index.html
```

---

## 2. Macro Conventions

### Macro file location — `_macro.html` (underscore prefix signals a partial/helper, not a standalone page)

```
flask/tests/templates/_macro.html
```

### Macro naming — lowercase, parameter names also lowercase

```html
<!-- flask/tests/templates/_macro.html -->
{% macro hello(name) %}Hello {{ name }}!{% endmacro %}
```

Only one macro file exists in the test suite. The leading underscore on `_macro.html` is the only naming pattern present.

---

## 3. Variable Naming in Templates

### Context variables — passed from view functions as lowercase snake_case names

```html
<!-- flask/examples/tutorial/flaskr/templates/blog/index.html -->
{% for post in posts %}
  <h1>{{ post['title'] }}</h1>
  <div class="about">by {{ post['username'] }} on {{ post['created'].strftime('%Y-%m-%d') }}</div>
  <p class="body">{{ post['body'] }}</p>
{% endfor %}
```

```html
<!-- flask/examples/javascript/js_example/templates/base.html -->
<li class="{% if js == 'fetch' %}active{% endif %}">
  <a href="{{ url_for('index', js='fetch') }}">Fetch</a>
```

### Global `g` object — accessed directly in templates

```html
<!-- flask/examples/tutorial/flaskr/templates/base.html -->
{% if g.user %}
  <li><span>{{ g.user['username'] }}</span>
```

### Loop variable — `loop.last` used for conditional rendering

```html
<!-- flask/examples/tutorial/flaskr/templates/blog/index.html -->
{% if not loop.last %}
  <hr>
{% endif %}
```

### Dict access — bracket notation (`post['title']`) used for row/dict objects; dot notation (`g.user`, `data.result`) used for objects and JS variables

```html
{{ post['title'] }}
{{ post['author_id'] }}
{{ g.user['id'] }}
```

---

## 4. Static File Organization

### Directory structure

```
flask/examples/tutorial/flaskr/static/
    style.css

flask/tests/test_apps/blueprintapp/apps/admin/static/
    css/
        test.css
```

Static files live directly inside the `static/` folder at the app or blueprint root. The blueprint admin app further subdivides by file type (`css/` subdirectory).

### CSS file naming — lowercase, no prefix, `.css` extension

```
style.css       (main application stylesheet)
test.css        (blueprint-level test file)
```

### Static URL generation — always via `url_for('static', filename=...)` in templates

```html
<!-- flask/examples/tutorial/flaskr/templates/base.html -->
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
```

### No JavaScript files — no `.js` static assets exist. All JavaScript is inline in templates.

---

## 5. CSS Conventions

### Methodology — custom, semantic CSS (not BEM, not utility-first). Element and descendant selectors used heavily; class names are lowercase kebab-case.

### Class naming — kebab-case (`.flash`, `.post`, `.about`, `.body`, `.action`, `.content`, `.danger`)

```css
/* flask/examples/tutorial/flaskr/static/style.css */
.content {
  padding: 0 1rem 1rem;
}

.flash {
  margin: 1em 0;
  padding: 1em;
  background: #cae6f6;
  border: 1px solid #377ba8;
}

.post > header {
  display: flex;
  align-items: flex-end;
  font-size: 0.85em;
}

.post .about {
  color: slategray;
  font-style: italic;
}

.post .body {
  white-space: pre-line;
}

input.danger {
  color: #cc2f2e;
}
```

### ID usage — one ID (`#result`) present in the JavaScript example; used minimally

```html
<!-- flask/examples/javascript/js_example/templates/base.html -->
<span id="result"></span>
```

### Element/descendant selectors — used for layout and typographic rules

```css
/* flask/examples/tutorial/flaskr/static/style.css */
nav {
  background: lightgray;
  display: flex;
  align-items: center;
  padding: 0 0.5rem;
}

nav h1 {
  flex: auto;
  margin: 0;
}

nav ul li a, nav ul li span, header .action {
  display: block;
  padding: 0.5rem;
}

.content > header {
  border-bottom: 1px solid lightgray;
  display: flex;
  align-items: flex-end;
}
```

### Units — `rem` for font-size-relative spacing; `em` for component-local spacing; no `px` except for `1px` borders

### External CSS via CDN — the JavaScript example links to external normalize.css and sakura.css from unpkg

```html
<!-- flask/examples/javascript/js_example/templates/base.html -->
<link rel="stylesheet" href="https://unpkg.com/normalize.css@8.0.1/normalize.css">
<link rel="stylesheet" href="https://unpkg.com/sakura.css@1.3.1/css/sakura.css">
```

---

## 6. JavaScript Patterns

No standalone `.js` files exist. All JavaScript is written inline in `<script>` blocks inside templates, placed in a `{% block script %}` at the end of the template body.

### Three styles of AJAX are demonstrated across the JavaScript example templates

#### Fetch API (modern, preferred)

```html
<!-- flask/examples/javascript/js_example/templates/fetch.html -->
{% block script %}
  <script>
    function addSubmit(ev) {
      ev.preventDefault();
      fetch({{ url_for('add')|tojson }}, {
        method: 'POST',
        body: new FormData(this)
      })
        .then(parseJSON)
        .then(addShow);
    }

    function parseJSON(response) {
      return response.json();
    }

    function addShow(data) {
      var span = document.getElementById('result');
      span.innerText = data.result;
    }

    var form = document.getElementById('calc');
    form.addEventListener('submit', addSubmit);
  </script>
{% endblock %}
```

#### XMLHttpRequest (legacy)

```html
<!-- flask/examples/javascript/js_example/templates/xhr.html -->
<script>
  function addSubmit(ev) {
    ev.preventDefault();
    var request = new XMLHttpRequest();
    request.addEventListener('load', addShow);
    request.open('POST', {{ url_for('add')|tojson }});
    request.send(new FormData(this));
  }

  function addShow() {
    var data = JSON.parse(this.responseText);
    var span = document.getElementById('result');
    span.innerText = data.result;
  }

  var form = document.getElementById('calc');
  form.addEventListener('submit', addSubmit);
</script>
```

#### jQuery (external library)

```html
<!-- flask/examples/javascript/js_example/templates/jquery.html -->
<script src="https://code.jquery.com/jquery-3.3.1.min.js"></script>
<script>
  function addSubmit(ev) {
    ev.preventDefault();
    $.ajax({
      method: 'POST',
      url: {{ url_for('add')|tojson }},
      data: $(this).serialize()
    }).done(addShow);
  }

  function addShow(data) {
    $('#result').text(data.result);
  }

  $('#calc').on('submit', addSubmit);
</script>
```

### Modern ES6+ with arrow functions (Celery example)

```html
<!-- flask/examples/celery/src/task_app/templates/index.html -->
<script>
  const taskForm = (formName, doPoll, report) => {
    document.forms[formName].addEventListener("submit", (event) => {
      event.preventDefault()
      fetch(event.target.action, {
        method: "POST",
        body: new FormData(event.target)
      })
        .then(response => response.json())
        .then(data => {
          report(null)
          const poll = () => {
            fetch(`/tasks/result/${data["result_id"]}`)
              .then(response => response.json())
              .then(data => {
                report(data)
                if (!data["ready"]) {
                  setTimeout(poll, 500)
                }
              })
          }
          if (doPoll) { poll() }
        })
    })
  }
</script>
```

### Flask URL injection into JavaScript — `{{ url_for(...)|tojson }}` is the standard pattern to pass server-side URLs safely into JS

```html
fetch({{ url_for('add')|tojson }}, { method: 'POST', ... })
request.open('POST', {{ url_for('add')|tojson }});
url: {{ url_for('add')|tojson }},
```

### Event listener style — `addEventListener` (not inline `onclick` attributes); `ev.preventDefault()` or `event.preventDefault()` used to intercept form submissions

### Variable declaration — `var` in the older examples (fetch, xhr, jquery); `const` / arrow functions in the newer Celery example; no `let` observed

### Quote style in JavaScript — double quotes in the Celery example; single quotes in the fetch/xhr/jquery examples. No enforced consistency.
