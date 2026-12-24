#!/bin/sh
set -e
export DEBUG="${DEBUG:-0}"
mkdir -p "${DATA_DIR:-/app/backend}"
cd /app/backend
python manage.py migrate --noinput
python manage.py shell -c "
from market.models import Category
for i,(s,n,e) in enumerate([('electronics','Elektronika','📱'),('clothes','Kiyim-kechak','👕'),('home','Uy-ro\'zg\'or','🛋️'),('transport','Transport','🚗'),('sport','Sport','⚽'),('books','Kitoblar','📖'),('other','Boshqalar','🎁')]):
    Category.objects.get_or_create(slug=s, defaults={'name':n,'icon':e,'order':i})
"
# Admin: DJANGO_SUPERUSER_USERNAME / PASSWORD berilsa bir marta yaratiladi
if [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py createsuperuser --noinput --email admin@example.com || true
fi
if [ -n "$BOT_TOKEN" ]; then
  (cd /app/telegram_bot && while true; do python bot.py || true; sleep 10; done) &
fi
exec gunicorn config.wsgi --bind "0.0.0.0:${PORT:-8000}"
