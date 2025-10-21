from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['JWT_SECRET_KEY'] = 'change-this-secret-for-prod'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)

db = SQLAlchemy(app)
jwt = JWTManager(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # plaintext for demo; use hashing in prod
    role = db.Column(db.String(50), default='engineer')  # engineer, reviewer, manager

class Component(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, default='')

class ChangeRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    status = db.Column(db.String(50), default='Draft')  # Draft, Pending, Approved, Rejected
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Impact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cr_id = db.Column(db.Integer, db.ForeignKey('change_request.id'), nullable=False)
    component_id = db.Column(db.Integer, db.ForeignKey('component.id'), nullable=False)
    notes = db.Column(db.Text, default='')

# Simple helpers
def user_has_role(user_id, roles):
    user = User.query.get(user_id)
    if not user:
        return False
    return user.role in roles

# Auth endpoints
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'username and password required'}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'username exists'}), 400
    user = User(username=data['username'], password=data['password'], role=data.get('role','engineer'))
    db.session.add(user)
    db.session.commit()
    return jsonify({'message':'user created'}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data.get('username'), password=data.get('password')).first()
    if not user:
        return jsonify({'error':'invalid credentials'}), 401
    token = create_access_token(identity=str(user.id))
    return jsonify({'access_token': token, 'role': user.role})

# Component endpoints
@app.route('/components', methods=['POST'])
@jwt_required()
def create_component():
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error':'name required'}), 400
    comp = Component(name=data['name'], description=data.get('description',''))
    db.session.add(comp)
    db.session.commit()
    return jsonify({'id': comp.id, 'name': comp.name}), 201

@app.route('/components', methods=['GET'])
@jwt_required()
def list_components():
    comps = Component.query.all()
    return jsonify([{'id':c.id,'name':c.name,'description':c.description} for c in comps])

# Change Request endpoints
@app.route('/crs', methods=['POST'])
@jwt_required()
def create_cr():
    user_id = get_jwt_identity()
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({'error':'title required'}), 400
    cr = ChangeRequest(title=data['title'], description=data.get('description',''), created_by=user_id)
    db.session.add(cr)
    db.session.commit()
    return jsonify({'id': cr.id, 'status': cr.status}), 201

@app.route('/crs', methods=['GET'])
@jwt_required()
def list_crs():
    crs = ChangeRequest.query.order_by(ChangeRequest.created_at.desc()).all()
    result = []
    for c in crs:
        impacts = Impact.query.filter_by(cr_id=c.id).all()
        comps = [{'id':imp.component_id, 'notes': imp.notes} for imp in impacts]
        result.append({
            'id': c.id,
            'title': c.title,
            'description': c.description,
            'status': c.status,
            'created_by': c.created_by,
            'created_at': c.created_at.isoformat(),
            'impacts': comps
        })
    return jsonify(result)

@app.route('/crs/<int:cr_id>/status', methods=['PUT'])
@jwt_required()
def update_cr_status(cr_id):
    user_id = get_jwt_identity()
    if not user_has_role(user_id, ['manager','reviewer']):
        return jsonify({'error':'insufficient permissions'}), 403
    data = request.get_json()
    new_status = data.get('status')
    if new_status not in ['Draft','Pending','Approved','Rejected']:
        return jsonify({'error':'invalid status'}), 400
    cr = ChangeRequest.query.get(cr_id)
    if not cr:
        return jsonify({'error':'cr not found'}), 404
    cr.status = new_status
    db.session.commit()
    return jsonify({'id': cr.id, 'status': cr.status})

@app.route('/crs/<int:cr_id>/impacts', methods=['POST'])
@jwt_required()
def add_impact(cr_id):
    data = request.get_json()
    if not data or not data.get('component_id'):
        return jsonify({'error':'component_id required'}), 400
    comp = Component.query.get(data['component_id'])
    if not comp:
        return jsonify({'error':'component not found'}), 404
    imp = Impact(cr_id=cr_id, component_id=comp.id, notes=data.get('notes',''))
    db.session.add(imp)
    db.session.commit()
    return jsonify({'id': imp.id, 'cr_id': imp.cr_id, 'component_id': imp.component_id}), 201

# Dashboard stats
@app.route('/dashboard/stats', methods=['GET'])
@jwt_required()
def dashboard_stats():
    total_crs = ChangeRequest.query.count()
    by_status = {}
    for s in ['Draft','Pending','Approved','Rejected']:
        by_status[s] = ChangeRequest.query.filter_by(status=s).count()
    return jsonify({'total_crs': total_crs, 'by_status': by_status})

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
