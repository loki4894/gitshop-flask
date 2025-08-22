from app import app

# Gunicorn entrypoint expects a variable named `application` or `app`
application = app
