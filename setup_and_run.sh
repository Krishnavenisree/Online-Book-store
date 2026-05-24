#!/bin/bash
echo "============================================"
echo "  BookNest - Django Bookstore Setup"
echo "============================================"
echo ""

echo "[1/5] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "[2/5] Installing dependencies..."
pip install -r requirements.txt

echo "[3/5] Running database migrations..."
python manage.py makemigrations
python manage.py migrate

echo "[4/5] Loading sample data (books + categories)..."
python manage.py seed_data

echo "[5/5] Creating superuser (admin panel)..."
echo ""
echo "--- Create your admin account below ---"
python manage.py createsuperuser

echo ""
echo "============================================"
echo "  Setup complete! Starting server..."
echo "  Visit: http://127.0.0.1:8000"
echo "  Admin: http://127.0.0.1:8000/admin"
echo "============================================"
python manage.py runserver
