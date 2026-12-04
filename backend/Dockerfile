FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "set -e; python manage.py migrate --noinput; if [ \"${DJANGO_BOOTSTRAP_ADMIN_ONCE:-}\" = \"1\" ] || [ \"${DJANGO_ADMIN_CREDENTIALS_ONCE:-}\" = \"1\" ]; then python manage.py bootstrap_superuser; fi; unset DJANGO_BOOTSTRAP_ADMIN_ONCE DJANGO_ADMIN_CREDENTIALS_ONCE DJANGO_BOOTSTRAP_ADMIN_USERNAME DJANGO_BOOTSTRAP_ADMIN_EMAIL DJANGO_BOOTSTRAP_ADMIN_PASSWORD; python manage.py collectstatic --noinput; exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000}"]
