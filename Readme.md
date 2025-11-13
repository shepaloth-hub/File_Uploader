# Uploads Project # Task 5 #

Django + Django REST Framework project for managing file uploads.

#### Description ###
This project allows uploading files via an API with an admin panel for management.  
The API supports:
- `GET /api/uploads/` : List all uploads (public)
- `GET /api/uploads/{id}/` : Retrieve details of a specific upload
- `POST /api/uploads/` : Upload a file (authenticated users only)

Uploaded files are stored in `media/uploads/`.
Each file has a `sha256` hash to verify its integrity.

## Requirements ##
- Python 3.10+
- Django 5.2+
- Django REST Framework

## Installation + Running ##
1. Create a virtual environment:
```bash
python -m venv venv
# On Linux and MacOS#

source venv/bin/activate
# On Windows #

venv\Scripts\activate
2. pip install -r requirements.txt
3. python manage.py migrate
4. python manage.py createsuperuser
5. python manage.py runserver
6. curl http://127.0.0.1:8000/api/uploads/
