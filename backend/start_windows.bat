@echo off
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py makemigrations market
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
pause
