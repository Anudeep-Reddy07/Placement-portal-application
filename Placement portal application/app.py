from flask import Flask
from applications.database import db
from applications.models import *

app=None

def create_app():
    app=Flask(__name__)
    app.debug=True
    app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///information.sqlite3'
    db.init_app(app)
    app.app_context().push()
    return app

app=create_app()
from applications.controllers import *
 
app.config['SECRET_KEY'] = 'secret123'

with app.app_context():
    db.create_all()

    if not Admin.query.first():
        admin = Admin(username="admin@gmail.com", password="admin123")
        db.session.add(admin)
        db.session.commit()

if __name__=='__main__':
    app.run()




