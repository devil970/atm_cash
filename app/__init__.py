from flask import Flask
from flask_mysqldb import MySQL

mysql = MySQL()

def create_app():
    app = Flask(__name__)
    app.secret_key = 'atm_secret_key_change_in_prod'

    app.config['MYSQL_HOST']        = 'localhost'
    app.config['MYSQL_USER']        = 'root'
    app.config['MYSQL_PASSWORD']    = ''
    app.config['MYSQL_DB']          = 'atm_system'
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

    mysql.init_app(app)

    from .routes import auth, atm, admin
    app.register_blueprint(auth.bp)
    app.register_blueprint(atm.bp)
    app.register_blueprint(admin.bp)

    return app
