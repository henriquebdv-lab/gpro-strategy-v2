from flask import Flask

from .config import Config
from .extensions import db, migrate


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401
    from .web.main import main_bp
    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()
        if not models.Profile.query.first():
            db.session.add(models.Profile(name="Perfil principal", token_env_name="GPRO_API_TOKEN"))
            db.session.commit()
    return app
