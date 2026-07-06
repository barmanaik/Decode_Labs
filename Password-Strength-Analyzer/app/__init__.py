from __future__ import annotations

import os

from flask import Flask

from app.utils.logger import configure_logging


def create_app(config_overrides: dict | None = None) -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["JSON_SORT_KEYS"] = False

    if config_overrides:
        app.config.update(config_overrides)

    configure_logging()

    from app.routes import bp as routes_bp

    app.register_blueprint(routes_bp)

    return app
