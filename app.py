import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'dev-secret-key'

db = SQLAlchemy(app)

class Product(db.Model):
    __tablename__ = 'product'
    product_id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String)

class Location(db.Model):
    __tablename__ = 'location'
    location_id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String)

class ProductMovement(db.Model):
    __tablename__ = 'product_movement'
    movement_id = db.Column(db.String, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    from_location = db.Column(db.String, db.ForeignKey('location.location_id'), nullable=True)
    to_location = db.Column(db.String, db.ForeignKey('location.location_id'), nullable=True)
    product_id = db.Column(db.String, db.ForeignKey('product.product_id'), nullable=False)
    qty = db.Column(db.Integer, nullable=False)

    product = db.relationship('Product', backref='movements', lazy=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/products')
def products():
    items = Product.query.order_by(Product.product_id).all()
    return render_template('products.html', products=items)

@app.route('/products/add', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        pid = request.form['product_id'].strip()
        name = request.form['name'].strip()
        desc = request.form.get('description', '').strip()
        if not pid or not name:
            flash('Product ID and Name required', 'danger')
            return redirect(url_for('add_product'))
        if Product.query.get(pid):
            flash('Product ID already exists', 'danger')
            return redirect(url_for('add_product'))
        p = Product(product_id=pid, name=name, description=desc)
        db.session.add(p)
        db.session.commit()
        flash('Product added', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', action='Add')

@app.route('/products/edit/<product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    p = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        p.name = request.form['name'].strip()
        p.description = request.form.get('description', '').strip()
        db.session.commit()
        flash('Product updated', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', action='Edit', product=p)

@app.route('/products/view/<product_id>')
def view_product(product_id):
    p = Product.query.get_or_404(product_id)
    return render_template('product_view.html', product=p)

@app.route('/products/delete/<product_id>', methods=['POST'])
def delete_product(product_id):
    p = Product.query.get_or_404(product_id)
    db.session.delete(p)
    db.session.commit()
    flash('Product deleted', 'success')
    return redirect(url_for('products'))

@app.route('/locations')
def locations():
    items = Location.query.order_by(Location.location_id).all()
    return render_template('locations.html', locations=items)

@app.route('/locations/add', methods=['GET', 'POST'])
def add_location():
    if request.method == 'POST':
        lid = request.form['location_id'].strip()
        name = request.form['name'].strip()
        desc = request.form.get('description', '').strip()
        if not lid or not name:
            flash('Location ID and Name required', 'danger')
            return redirect(url_for('add_location'))
        if Location.query.get(lid):
            flash('Location ID already exists', 'danger')
            return redirect(url_for('add_location'))
        l = Location(location_id=lid, name=name, description=desc)
        db.session.add(l)
        db.session.commit()
        flash('Location added', 'success')
        return redirect(url_for('locations'))
    return render_template('location_form.html', action='Add')

@app.route('/locations/edit/<location_id>', methods=['GET', 'POST'])
def edit_location(location_id):
    l = Location.query.get_or_404(location_id)
    if request.method == 'POST':
        l.name = request.form['name'].strip()
        l.description = request.form.get('description', '').strip()
        db.session.commit()
        flash('Location updated', 'success')
        return redirect(url_for('locations'))
    return render_template('location_form.html', action='Edit', location=l)

@app.route('/locations/view/<location_id>')
def view_location(location_id):
    l = Location.query.get_or_404(location_id)
    return render_template('location_view.html', location=l)

@app.route('/locations/delete/<location_id>', methods=['POST'])
def delete_location(location_id):
    l = Location.query.get_or_404(location_id)
    db.session.delete(l)
    db.session.commit()
    flash('Location deleted', 'success')
    return redirect(url_for('locations'))

@app.route('/movements')
def movements():
    moves = ProductMovement.query.order_by(ProductMovement.timestamp.desc()).all()
    return render_template('movements.html', movements=moves)

@app.route('/movements/add', methods=['GET', 'POST'])
def add_movement():
    products = Product.query.order_by(Product.product_id).all()
    locations = Location.query.order_by(Location.location_id).all()
    if request.method == 'POST':
        product_id = request.form['product_id']
        from_location = request.form.get('from_location') or None
        to_location = request.form.get('to_location') or None
        qty = int(request.form['qty'])
        if qty <= 0:
            flash('Quantity must be positive', 'danger')
            return redirect(url_for('add_movement'))
        if not from_location and not to_location:
            flash('Either from_location or to_location must be set', 'danger')
            return redirect(url_for('add_movement'))
        if product_id is None or not Product.query.get(product_id):
            flash('Valid product required', 'danger')
            return redirect(url_for('add_movement'))
        mid = str(uuid.uuid4())
        mv = ProductMovement(movement_id=mid, timestamp=datetime.utcnow(),
                             from_location=from_location, to_location=to_location,
                             product_id=product_id, qty=qty)
        db.session.add(mv)
        db.session.commit()
        flash('Movement recorded', 'success')
        return redirect(url_for('movements'))
    return render_template('movement_form.html', products=products, locations=locations)

@app.route('/movements/view/<movement_id>')
def view_movement(movement_id):
    mv = ProductMovement.query.get_or_404(movement_id)
    return render_template('movement_view.html', movement=mv)

@app.route('/movements/delete/<movement_id>', methods=['POST'])
def delete_movement(movement_id):
    mv = ProductMovement.query.get_or_404(movement_id)
    db.session.delete(mv)
    db.session.commit()
    flash('Movement deleted', 'success')
    return redirect(url_for('movements'))

@app.route('/report/balance')
def report_balance():
    balances = {}
    products = Product.query.order_by(Product.product_id).all()
    locations = Location.query.order_by(Location.location_id).all()
    movements = ProductMovement.query.order_by(ProductMovement.timestamp).all()

    for m in movements:
        pid = m.product_id
        q = m.qty
        if m.to_location:
            key = (pid, m.to_location)
            balances[key] = balances.get(key, 0) + q
        if m.from_location:
            key = (pid, m.from_location)
            balances[key] = balances.get(key, 0) - q

    rows = []
    for (pid, lid), qty in balances.items():
        if qty == 0:
            continue
        product = Product.query.get(pid)
        location = Location.query.get(lid)
        rows.append({
            'product_id': pid,
            'product_name': product.name if product else '(deleted product)',
            'location_id': lid,
            'location_name': location.name if location else '(deleted location)',
            'qty': qty
        })

    rows.sort(key=lambda r: (r['product_id'], r['location_id']))
    return render_template('report_balance.html', rows=rows)

if __name__ == '__main__':
    app.run(debug=True)
