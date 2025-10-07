import random
import uuid
from datetime import datetime, timedelta
from app import db, Product, Location, ProductMovement

def seed():
    db.create_all()

    products = [
        Product(product_id='P-A', name='Product A', description='Sample product A'),
        Product(product_id='P-B', name='Product B', description='Sample product B'),
        Product(product_id='P-C', name='Product C', description='Sample product C'),
    ]
    for p in products:
        if not Product.query.get(p.product_id):
            db.session.add(p)

    locations = [
        Location(location_id='L-X', name='Warehouse X', description='Main warehouse X'),
        Location(location_id='L-Y', name='Warehouse Y', description='Secondary Y'),
        Location(location_id='L-Z', name='Store Z', description='Retail store Z'),
    ]
    for l in locations:
        if not Location.query.get(l.location_id):
            db.session.add(l)

    db.session.commit()

    loc_ids = [l.location_id for l in locations]
    prod_ids = [p.product_id for p in products]

    now = datetime.utcnow()
    movements = []
    for i in range(20):
        pid = random.choice(prod_ids)
        t = random.choice(['in', 'out', 'transfer'])
        qty = random.randint(1, 10)
        ts = now - timedelta(days=random.randint(0, 10), hours=random.randint(0,23))
        mid = str(uuid.uuid4())

        if t == 'in':
            mv = ProductMovement(
                movement_id=mid, timestamp=ts, from_location=None,
                to_location=random.choice(loc_ids), product_id=pid, qty=qty
            )
        elif t == 'out':
            mv = ProductMovement(
                movement_id=mid, timestamp=ts, from_location=random.choice(loc_ids),
                to_location=None, product_id=pid, qty=qty
            )
        else:
            a, b = random.sample(loc_ids, 2)
            mv = ProductMovement(
                movement_id=mid, timestamp=ts, from_location=a,
                to_location=b, product_id=pid, qty=qty
            )
        movements.append(mv)

    for mv in movements:
        db.session.add(mv)
    db.session.commit()
    print("Seeded DB with products, locations and 20 movements.")

if __name__ == '__main__':
    seed()
