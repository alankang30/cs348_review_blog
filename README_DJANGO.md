Music Review Blog (Django)

This repository contains a minimal Django app for reviewing music albums.

Quick start (Windows PowerShell):

1. Create and activate a virtualenv (recommended):

   python -m venv .venv; .\.venv\Scripts\Activate.ps1

2. Install dependencies:

   pip install -r requirements.txt

3. Apply migrations and run the dev server:

   python manage.py migrate
   python manage.py runserver

Open http://127.0.0.1:8000/ to view the reviews list. You can create, edit and delete reviews.
