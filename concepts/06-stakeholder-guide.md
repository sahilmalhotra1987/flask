# Stakeholder Guide — Flask Web Framework

---

## Role 1: Junior Web Developer

**Role card:**

| | |
|---|---|
| **What they care about** | Getting a working web page or API endpoint up and running quickly |
| **What they can do here** | Learn Flask's patterns, follow the tutorial app, build simple routes and views |
| **What to tell them in a meeting** | "Flask is the scaffold you hang your application on. You write the functions that handle each page; Flask handles everything around it." |

**Explain this to a non-technical Junior Developer:** Flask is like a postbox sorter. When someone sends a letter (a web request) to your building (your server), Flask reads the address, figures out which employee (your function) should open it, and makes sure the reply goes back to the right person. You write the employees; Flask runs the postroom.

**FAQ:**

| Question | Answer |
|---|---|
| How do I make a new page? | Decorate a function with `@app.route("/your-url")` and return what should appear on that page. |
| How do I pass data to a template? | Pass it as a keyword argument to `render_template("page.html", my_data=value)` and use `{{ my_data }}` in the template. |
| How do I redirect after a form submission? | Return `redirect(url_for("endpoint_name"))` from your view function. |
| Why does `request` say "working outside of request context"? | You're accessing `request` somewhere it doesn't exist yet — only use it inside a view function or a before-request hook. |
| How do I debug errors? | Set `DEBUG=True` in development; Flask shows a detailed browser-based debugger. Never use this in production. |

---

## Role 2: Senior / Lead Developer

**Role card:**

| | |
|---|---|
| **What they care about** | Application architecture, maintainability, security, testability, and team productivity |
| **What they can do here** | Design the blueprint structure, configure environments, set up application factories, review extension choices |
| **What to tell them in a meeting** | "Flask gives us the routing and request lifecycle machinery; we own every architectural decision above that. Blueprints are our team boundaries." |

**Explain this to a non-technical Senior Developer:** Think of Flask as the phone system in an office building. It routes incoming calls (requests) to the right desk (view function). It doesn't dictate how many departments you have, what they do, or how they talk to each other. You design the org chart (blueprints); Flask routes the calls.

**FAQ:**

| Question | Answer |
|---|---|
| How do we support multiple environments safely? | Use an application factory (`create_app()`), load config from environment variables, and never commit secret keys. |
| How do we structure a large app? | Blueprints per business domain; one blueprint = one team's ownership boundary. |
| How do we test Flask apps reliably? | Create the app with the application factory in test mode; use `app.test_client()` for HTTP-level tests. |
| How do we prevent test state leakage between tests? | Each test should create a fresh application instance via the factory with a separate test database. |
| Can Flask run async code? | Yes, with `async def` view functions and the optional `asgiref` dependency. |

---

## Role 3: DevOps / Deployment Engineer

**Role card:**

| | |
|---|---|
| **What they care about** | Running Flask reliably in production, scaling it, keeping it secure, and managing configuration safely |
| **What they can do here** | Configure the production server, set environment variables, manage secrets, set up process managers |
| **What to tell them in a meeting** | "Flask is the application; it talks to the outside world through a WSGI interface. You point Gunicorn or uWSGI at it, and Flask handles the rest." |

**Explain this to a non-technical DevOps engineer:** Flask is the engine; the production web server (Gunicorn) is the chassis. You handle the chassis — starting it, scaling it, monitoring it. Flask handles what happens inside the engine on every request.

**FAQ:**

| Question | Answer |
|---|---|
| Is `flask run` suitable for production? | No. It's a development server only. Use Gunicorn, uWSGI, or Waitress in production. |
| How do I pass secrets to the application? | Via environment variables. Never in code or committed config files. |
| How does Flask integrate with Nginx? | Nginx handles HTTPS termination and static files; it forwards dynamic requests to Flask via Gunicorn using the WSGI protocol. |
| What does `FLASK_DEBUG=0` do? | Disables debug mode, preventing internal error details from being shown to end users. |
| How do I add CLI management commands for the production app? | Register them with `@app.cli.command()` or within blueprints; run them with `flask <command-name>`. |

---

## Role 4: End User / Visitor

**Role card:**

| | |
|---|---|
| **What they care about** | Fast, reliable pages; staying logged in; forms that work; friendly error messages |
| **What they can do here** | Use the web application built on Flask — they never interact with Flask directly |
| **What to tell them in a meeting** | "Flask is invisible to you. It's the technology inside every page you load — you interact with the web application, not with Flask." |

**Explain this to a non-technical End User:** Flask is like the kitchen in a restaurant. You (the customer) only see the menu and the food. The kitchen is what makes your order happen, but you never see it or need to think about it. If the kitchen works well, you get great food fast. If it breaks, your order never arrives.

**FAQ:**

| Question | Answer |
|---|---|
| Why was I logged out? | Your session expired (it has a time limit), you cleared your cookies, or the application was updated with a new secret key. |
| Why did the page say "500 Internal Server Error"? | Something went wrong on the server side. If this persists, report it to support. |
| Why was my form submission not accepted? | A required field may have been empty, or the data didn't meet a validation rule. The page should show an error message explaining what to fix. |

---

## Role 5: Open Source Contributor / Framework Maintainer

**Role card:**

| | |
|---|---|
| **What they care about** | Correctness, backwards compatibility, security, performance, and community health |
| **What they can do here** | Read source, fix bugs, add features, write documentation, review pull requests |
| **What to tell them in a meeting** | "Flask is a mature, stable framework. Every change must consider backwards compatibility across thousands of applications that depend on it." |

**Explain this to a non-technical Contributor:** Flask is a product used by millions of developers worldwide. Changing it is like changing the rules of a popular game — even a small rule change affects every player. Contributors must think carefully about what breaking any given rule would do to all existing games being played.

**FAQ:**

| Question | Answer |
|---|---|
| Where is the sansio folder and why does it exist? | It contains IO-free Flask logic that can be reused by alternative implementations (like Quart). Code there must not perform any IO operations. |
| How do I run the tests? | Install test dependencies and run `pytest` from the `flask/` directory. |
| What is the policy on breaking changes? | Flask follows semantic versioning. Breaking changes are reserved for major version bumps and are documented in `CHANGES.rst`. |
| How do signals work? | Flask uses the blinker library. Signals are named events broadcast at lifecycle moments; subscribers can listen without coupling to Flask internals. |

---

**What to read next:** [07-data-contracts.md](07-data-contracts.md) — what flows in and out in business terms
