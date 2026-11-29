.. currentmodule:: flask

Blog Blueprint
==============

You'll use the same techniques you learned about when writing the
authentication blueprint to write the blog blueprint. The blog should
list all posts, allow logged in users to create posts, and allow the
author of a post to edit or delete it.

As you implement each view, keep the development server running. As you
save your changes, try going to the URL in your browser and testing them
out.

The Blueprint
-------------

Define the blueprint and register it in the application factory.

.. code-block:: python
    :caption: ``flaskr/blog.py``

    from flask import (
        Blueprint, flash, g, redirect, render_template, request, url_for
    )
    from werkzeug.exceptions import abort

    from flaskr.auth import login_required
    from flaskr.db import get_db

    bp = Blueprint('blog', __name__)

Import and register the blueprint from the factory using
:meth:`app.register_blueprint() <Flask.register_blueprint>`. Place the
new code at the end of the factory function before returning the app.

.. code-block:: python
    :caption: ``flaskr/__init__.py``

    def create_app():
        app = ...
        # existing code omitted

        from . import blog
        app.register_blueprint(blog.bp)
        app.add_url_rule('/', endpoint='index')

        return app


Unlike the auth blueprint, the blog blueprint does not have a
``url_prefix``. So the ``index`` view will be at ``/``, the ``create``
view at ``/create``, and so on. The blog is the main feature of Flaskr,
so it makes sense that the blog index will be the main index.

However, the endpoint for the ``index`` view defined below will be
``blog.index``. Some of the authentication views referred to a plain
``index`` endpoint. :meth:`app.add_url_rule() <Flask.add_url_rule>`
associates the endpoint name ``'index'`` with the ``/`` url so that
``url_for('index')`` or ``url_for('blog.index')`` will both work,
generating the same ``/`` URL either way.

In another application you might give the blog blueprint a
``url_prefix`` and define a separate ``index`` view in the application
factory, similar to the ``hello`` view. Then the ``index`` and
``blog.index`` endpoints and URLs would be different.


Index
-----

The index will show all of the posts, most recent first. A ``JOIN`` is
used so that the author information from the ``user`` table is
available in the result.

.. code-block:: python
    :caption: ``flaskr/blog.py``

    @bp.route('/')
    def index():
        db = get_db()
        posts = db.execute(
            'SELECT p.id, title, body, created, author_id, username'
            ' FROM post p JOIN user u ON p.author_id = u.id'
            ' ORDER BY created DESC'
        ).fetchall()
        return render_template('blog/index.html', posts=posts)

.. code-block:: html+jinja
    :caption: ``flaskr/templates/blog/index.html``

    {% extends 'base.html' %}

    {% block header %}
      <h1>{% block title %}Posts{% endblock %}</h1>
      {% if g.user %}
        <a class="action" href="{{ url_for('blog.create') }}">New</a>
      {% endif %}
    {% endblock %}

    {% block content %}
      {% for post in posts %}
        <article class="post">
          <header>
            <div>
              <h1>{{ post['title'] }}</h1>
              <div class="about">by {{ post['username'] }} on {{ post['created'].strftime('%Y-%m-%d') }}</div>
            </div>
            {% if g.user['id'] == post['author_id'] %}
              <a class="action" href="{{ url_for('blog.update', id=post['id']) }}">
                <svg class="icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
                  <path fill="currentColor" d="M12.146.146a.5.5 0 0 1 .708 0l3 3a.5.5 0 0 1 0 .708l-10 10a.5.5 0 0 1-.168.11l-5 2a.5.5 0 0 1-.65-.65l2-5a.5.5 0 0 1 .11-.168zM11.207 2.5 13.5 4.793 14.793 3.5 12.5 1.207zm1.586 3L10.5 3.207 4 9.707V10h.5a.5.5 0 0 1 .5.5v.5h.5a.5.5 0 0 1 .5.5v.5h.293zm-9.761 5.175-.106.106-1.528 3.821 3.821-1.528.106-.106A.5.5 0 0 1 5 12.5V12h-.5a.5.5 0 0 1-.5-.5V11h-.5a.5.5 0 0 1-.468-.325"/>
                </svg>
                Edit
              </a>
              {% with inline=true %}
                {% include 'blog/_delete.html' %}
              {% endwith %}
            {% endif %}
          </header>
          <p class="body">{{ post['body'] }}</p>
        </article>
        {% if not loop.last %}
          <hr>
        {% endif %}
      {% endfor %}
    {% endblock %}

When a user is logged in, the ``header`` block adds a link to the
``create`` view. When the user is the author of a post, they'll see an
"Edit" link to the ``update`` view for that post. The link shows a pencil
icon next to the "Edit" label, and a "Delete" button included from
``blog/_delete.html`` (trash icon next to the label) that posts to the
``delete`` view for that post. ``loop.last`` is a special variable
available inside `Jinja for loops`_. It's used to display a line after
each post except the last one, to visually separate them.

.. _Jinja for loops: https://jinja.palletsprojects.com/templates/#for


Create
------

The ``create`` view works the same as the auth ``register`` view. Either
the form is displayed, or the posted data is validated and the post is
added to the database or an error is shown.

The ``login_required`` decorator you wrote earlier is used on the blog
views. A user must be logged in to visit these views, otherwise they
will be redirected to the login page.

.. code-block:: python
    :caption: ``flaskr/blog.py``

    @bp.route('/create', methods=('GET', 'POST'))
    @login_required
    def create():
        if request.method == 'POST':
            title = request.form['title']
            body = request.form['body']
            error = None

            if not title:
                error = 'Title is required.'

            if error is not None:
                flash(error)
            else:
                db = get_db()
                db.execute(
                    'INSERT INTO post (title, body, author_id)'
                    ' VALUES (?, ?, ?)',
                    (title, body, g.user['id'])
                )
                db.commit()
                return redirect(url_for('blog.index'))

        return render_template('blog/create.html')

.. code-block:: html+jinja
    :caption: ``flaskr/templates/blog/create.html``

    {% extends 'base.html' %}

    {% block header %}
      <h1>{% block title %}New Post{% endblock %}</h1>
    {% endblock %}

    {% block content %}
      <form method="post">
        <label for="title">Title</label>
        <input name="title" id="title" value="{{ request.form['title'] }}" required>
        <label for="body">Body</label>
        <textarea name="body" id="body">{{ request.form['body'] }}</textarea>
        <input type="submit" value="Save">
      </form>
    {% endblock %}


Update
------

Both the ``update`` and ``delete`` views will need to fetch a ``post``
by ``id`` and check if the author matches the logged in user. To avoid
duplicating code, you can write a function to get the ``post`` and call
it from each view.

.. code-block:: python
    :caption: ``flaskr/blog.py``

    def get_post(id, check_author=True):
        post = get_db().execute(
            'SELECT p.id, title, body, created, author_id, username'
            ' FROM post p JOIN user u ON p.author_id = u.id'
            ' WHERE p.id = ?',
            (id,)
        ).fetchone()

        if post is None:
            abort(404, f"Post id {id} doesn't exist.")

        if check_author and post['author_id'] != g.user['id']:
            abort(403)

        return post

:func:`abort` will raise a special exception that returns an HTTP status
code. It takes an optional message to show with the error, otherwise a
default message is used. ``404`` means "Not Found", and ``403`` means
"Forbidden". (``401`` means "Unauthorized", but you redirect to the
login page instead of returning that status.)

The ``check_author`` argument is defined so that the function can be
used to get a ``post`` without checking the author. This would be useful
if you wrote a view to show an individual post on a page, where the user
doesn't matter because they're not modifying the post.

.. code-block:: python
    :caption: ``flaskr/blog.py``

    @bp.route('/<int:id>/update', methods=('GET', 'POST'))
    @login_required
    def update(id):
        post = get_post(id)

        if request.method == 'POST':
            title = request.form['title']
            body = request.form['body']
            error = None

            if not title:
                error = 'Title is required.'

            if error is not None:
                flash(error)
            else:
                db = get_db()
                db.execute(
                    'UPDATE post SET title = ?, body = ?'
                    ' WHERE id = ?',
                    (title, body, id)
                )
                db.commit()
                return redirect(url_for('blog.index'))

        return render_template('blog/update.html', post=post)

Unlike the views you've written so far, the ``update`` function takes
an argument, ``id``. That corresponds to the ``<int:id>`` in the route.
A real URL will look like ``/1/update``. Flask will capture the ``1``,
ensure it's an :class:`int`, and pass it as the ``id`` argument. If you
don't specify ``int:`` and instead do ``<id>``, it will be a string.
To generate a URL to the update page, :func:`url_for` needs to be passed
the ``id`` so it knows what to fill in:
``url_for('blog.update', id=post['id'])``. This is also in the
``index.html`` file above.

The ``create`` and ``update`` views look very similar. The main
difference is that the ``update`` view uses a ``post`` object and an
``UPDATE`` query instead of an ``INSERT``. With some clever refactoring,
you could use one view and template for both actions, but for the
tutorial it's clearer to keep them separate.

.. code-block:: html+jinja
    :caption: ``flaskr/templates/blog/update.html``

    {% extends 'base.html' %}

    {% block header %}
      <h1>{% block title %}Edit "{{ post['title'] }}"{% endblock %}</h1>
    {% endblock %}

    {% block content %}
      <form method="post">
        <label for="title">Title</label>
        <input name="title" id="title"
          value="{{ request.form['title'] or post['title'] }}" required>
        <label for="body">Body</label>
        <textarea name="body" id="body">{{ request.form['body'] or post['body'] }}</textarea>
        <input type="submit" value="Save">
      </form>
      <hr>
      {% include 'blog/_delete.html' %}
    {% endblock %}

This template has two forms. The first posts the edited data to the
current page (``/<id>/update``). The second is the shared delete
partial, included from ``blog/_delete.html``.

The pattern ``{{ request.form['title'] or post['title'] }}`` is used to
choose what data appears in the form. When the form hasn't been
submitted, the original ``post`` data appears, but if invalid form data
was posted you want to display that so the user can fix the error, so
``request.form`` is used instead. :data:`.request` is another variable
that's automatically available in templates.


Delete
------

The delete control lives in a small shared template so the list and edit
pages stay in sync.

.. code-block:: html+jinja
    :caption: ``flaskr/templates/blog/_delete.html``

    <form {% if inline %}class="inline" {% endif %}action="{{ url_for('blog.delete', id=post['id']) }}" method="post">
      <button class="danger" type="submit" onclick="return confirm('Are you sure?');">
        <svg class="icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
          <path fill="currentColor" d="M5.5 1a.5.5 0 0 0-.5.5V2H2v1h1v10.5A1.5 1.5 0 0 0 4.5 15h7a1.5 1.5 0 0 0 1.5-1.5V3h1V2h-3v-.5a.5.5 0 0 0-.5-.5h-5zM6 2h4v0H6v0zM4 3h8v10.5a.5.5 0 0 1-.5.5h-7a.5.5 0 0 1-.5-.5V3zm2 2v7h1V5H6zm3 0v7h1V5H9z"/>
        </svg>
        Delete
      </button>
    </form>

``index.html`` and ``update.html`` include this partial. The list passes
``inline=true`` so the form sits beside Edit; the edit page omits that
and keeps the full-width danger button under the save form. The button
shows a trash icon next to the "Delete" label and uses some JavaScript
to show a confirmation dialog before submitting. The delete view has no
page of its own — it only handles ``POST`` to ``/<id>/delete`` and then
redirects to the ``index`` view.

.. code-block:: python
    :caption: ``flaskr/blog.py``

    @bp.route('/<int:id>/delete', methods=('POST',))
    @login_required
    def delete(id):
        get_post(id)
        db = get_db()
        db.execute('DELETE FROM post WHERE id = ?', (id,))
        db.commit()
        return redirect(url_for('blog.index'))

Page Views
----------

Flaskr records a page view for each successful HTML ``GET`` response,
except for static files and the stats page itself. Create a stats
blueprint that inserts a row after the request and shows aggregate
counts to any logged-in user. The page shows sitewide totals only — not
who visited which URL.

.. code-block:: python
    :caption: ``flaskr/stats.py``

    from datetime import datetime

    from flask import (
        Blueprint, g, render_template, request
    )

    from flaskr.auth import login_required
    from flaskr.db import get_db

    bp = Blueprint('stats', __name__)

    ENDPOINT_LABELS = {
        'blog.index': 'Index',
        'blog.create': 'New post',
        'blog.update': 'Edit',
        'auth.login': 'Log In',
        'auth.register': 'Register',
        'auth.logout': 'Log Out',
        'hello': 'Hello',
    }

    @bp.after_app_request
    def record_page_view(response):
        if (
            request.method != 'GET'
            or response.status_code != 200
            or not response.mimetype
            or not response.mimetype.startswith('text/html')
            or request.endpoint is None
            or request.endpoint == 'static'
            or request.endpoint.startswith('static.')
            or request.endpoint == 'stats.index'
        ):
            return response

        user_id = None if g.user is None else g.user['id']
        try:
            db = get_db()
            db.execute(
                'INSERT INTO page_view (viewed, endpoint, path, user_id)'
                ' VALUES (?, ?, ?, ?)',
                (
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    request.endpoint,
                    request.path,
                    user_id,
                ),
            )
            db.commit()
        except Exception:
            # Recording must not turn a successful page into an error response.
            pass
        return response

    @bp.route('/stats')
    @login_required
    def index():
        db = get_db()
        total = db.execute('SELECT COUNT(id) FROM page_view').fetchone()[0]
        anonymous = db.execute(
            'SELECT COUNT(id) FROM page_view WHERE user_id IS NULL'
        ).fetchone()[0]
        logged_in = db.execute(
            'SELECT COUNT(id) FROM page_view WHERE user_id IS NOT NULL'
        ).fetchone()[0]
        by_endpoint = db.execute(
            'SELECT endpoint, COUNT(id) AS views FROM page_view'
            ' GROUP BY endpoint ORDER BY views DESC'
        ).fetchall()
        by_page = [
            {
                'label': ENDPOINT_LABELS.get(row['endpoint'], row['endpoint']),
                'views': row['views'],
                'share': (100.0 * row['views'] / total) if total else 0,
            }
            for row in by_endpoint
        ]
        by_day = db.execute(
            'SELECT date(viewed) AS day, COUNT(id) AS views FROM page_view'
            ' GROUP BY day ORDER BY day DESC'
        ).fetchall()
        return render_template(
            'stats/index.html',
            total=total,
            anonymous=anonymous,
            logged_in=logged_in,
            by_page=by_page,
            by_day=by_day,
        )

The recorder stores the local wall-clock time so "By day" matches the
machine running the app. If recording fails (for example the database
was never re-initialized after adding ``page_view``), the page still
returns successfully.

Import and register the blueprint in the factory:

.. code-block:: python
    :caption: ``flaskr/__init__.py``

    def create_app():
        app = ...
        # existing code omitted

        from . import stats
        app.register_blueprint(stats.bp)

        return app

Add a ``Stats`` link to ``base.html`` for logged-in users, then create
the stats template. Map endpoint names to readable labels and pass a
``share`` percentage for the CSS bar under each page row:

.. code-block:: html+jinja
    :caption: ``flaskr/templates/stats/index.html``

    {% extends 'base.html' %}

    {% block header %}
      <h1>{% block title %}Stats{% endblock %}</h1>
    {% endblock %}

    {% block content %}
      <div class="stats">
        <div class="stats-summary">
          <div>
            <div class="stats-value">{{ total }}</div>
            <div class="stats-label">Total views</div>
          </div>
          <div>
            <div class="stats-value">{{ anonymous }}</div>
            <div class="stats-label">Anonymous</div>
          </div>
          <div>
            <div class="stats-value">{{ logged_in }}</div>
            <div class="stats-label">Logged in</div>
          </div>
        </div>

        <h2>By page</h2>
        <table class="stats-table">
          <tbody>
            {% for row in by_page %}
              <tr>
                <td>
                  {{ row['label'] }}
                  <div class="stats-bar" style="width: {{ row['share'] }}%"></div>
                </td>
                <td class="stats-count">{{ row['views'] }}</td>
              </tr>
            {% else %}
              <tr>
                <td colspan="2" class="stats-empty">No views yet.</td>
              </tr>
            {% endfor %}
          </tbody>
        </table>

        <h2>By day</h2>
        <table class="stats-table">
          <tbody>
            {% for row in by_day %}
              <tr>
                <td>{{ row['day'] }}</td>
                <td class="stats-count">{{ row['views'] }}</td>
              </tr>
            {% else %}
              <tr>
                <td colspan="2" class="stats-empty">No views yet.</td>
              </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    {% endblock %}

Congratulations, you've now finished writing your application! Take some
time to try out everything in the browser. However, there's still more
to do before the project is complete.

Continue to :doc:`install`.
