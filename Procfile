web: python manage.py migrate --no-input && python manage.py seed_demo_data && gunicorn campusconnect.wsgi:application --bind 0.0.0.0:$PORT
