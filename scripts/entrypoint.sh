#!/bin/sh
set -e
python manage.py migrate --noinput
python manage.py shell -c "
from django.db import connection
from django.db.utils import DatabaseError

try:
    with connection.cursor() as cursor:
        cursor.execute('CREATE EXTENSION IF NOT EXISTS vector')
except DatabaseError as exc:
    print(f'warning: could not enable pgvector ({exc})')
"
python manage.py collectstatic --noinput
exec "$@"