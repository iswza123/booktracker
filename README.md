# Book Tracker

A reading-list web app built with **Django 5.2**. Every user has their own shelf: add books, track what you are reading, rate what you have finished, and see your reading stats at a glance.

## Features

- Sign up, log in and log out (Django's built-in authentication)
- Private shelves: you can only see and change your own books
- Add, view, edit and delete books (title, author, status, rating, pages, notes)
- Statuses: Want to read, Reading, Finished
- Ratings from 1 to 5 stars, allowed only on finished books
- Finish date is set automatically when you mark a book as finished
- Search by title or author, filter by status, sort by recent / title / rating
- Pagination that keeps your search and filters
- Dashboard with totals, pages read and average rating
- Django admin panel
- 15 automated tests

## Getting started

You need **Python 3.10 or newer** (check with `python3 --version`).

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create the database
python manage.py migrate

# 4. (Optional) add a demo user with sample books
python manage.py seed_demo        # username: demo   password: demo12345

# 5. Start the server
python manage.py runserver
```

Open http://127.0.0.1:8000. To use the admin panel at `/admin/`, create an admin account first:

```bash
python manage.py createsuperuser
```

## Run the tests

```bash
python manage.py test
```

## Project structure

```
config/            project settings and root URLs
accounts/          sign-up view and URLs (login/logout come from Django)
books/             the main app
  models.py        Book model (status, rating rules, finish date)
  views.py         list, detail, create, update and delete views
  forms.py         BookForm
  admin.py         admin configuration
  tests.py         model and view tests
  management/      seed_demo command
templates/         HTML templates
static/css/        stylesheet
```

## How it works

- Views are class-based. A shared mixin, `OwnBooksMixin`, filters every query to the logged-in user, so another user's book returns a 404.
- `Book.clean()` blocks ratings on unfinished books; `Book.save()` keeps `finished_on` in sync with the status.
- The list view builds the dashboard numbers with a single database aggregate query.
- Logout uses a POST form, as required by current Django versions.

## Settings for production

The defaults are for development only. Before deploying, set these environment variables:

| Variable                | Purpose                                         |
| ----------------------- | ----------------------------------------------- |
| `DJANGO_SECRET_KEY`     | A long random secret                            |
| `DJANGO_DEBUG`          | Set to `0`                                      |
| `DJANGO_ALLOWED_HOSTS`  | Comma-separated hostnames, e.g. `mysite.com`    |

Then run `python manage.py collectstatic` and serve with a production server such as gunicorn. Do not use the `seed_demo` command in production.

## Ideas to extend

- Book cover images or Open Library lookups by ISBN
- Reading goals per year
- Tags or genres
- A REST API with Django REST Framework
- Deploy to Render or PythonAnywhere

## License

MIT
