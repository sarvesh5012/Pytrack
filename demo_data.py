from app import db, User, Component
from app import app
with app.app_context():
    # create users
    if not User.query.filter_by(username='engineer1').first():
        u1 = User(username='engineer1', password='pass', role='engineer')
        u2 = User(username='reviewer1', password='pass', role='reviewer')
        u3 = User(username='manager1', password='pass', role='manager')
        db.session.add_all([u1,u2,u3])
    # components
    if not Component.query.filter_by(name='Battery').first():
        c1 = Component(name='Battery', description='Battery module')
        c2 = Component(name='PCB', description='Main board')
        db.session.add_all([c1, c2])
    db.session.commit()
    print('Demo data created.')
