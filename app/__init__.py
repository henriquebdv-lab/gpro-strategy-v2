from flask import Flask

from .config import Config
from .extensions import db, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401
    from .web.main import main_bp

    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()

    return app
