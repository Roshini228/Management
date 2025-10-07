# Inventory Management Flask App

SQLite-based Flask app for product/location/movement tracking.
Run:
```
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
export FLASK_APP=app.py
flask initdb   # or run python -c "from app import db; db.create_all()"
python seed.py
flask run
```
