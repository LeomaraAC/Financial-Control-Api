from __future__ import annotations

from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager
from flasgger import Swagger
from werkzeug.exceptions import HTTPException

from config import get_config
from src.shared.database import create_all, init_db, remove_session
from src.shared.exceptions import DomainError


def create_app(config_name: str | None = None, overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    if overrides:
        app.config.update(overrides)

    init_db(
        app.config["SQLALCHEMY_DATABASE_URI"],
        echo=app.config["SQLALCHEMY_ECHO"],
    )

    jwt = JWTManager(app)
    Swagger(app, template=_swagger_template())

    _register_cors(app)
    _register_error_handlers(app)
    _register_jwt_handlers(jwt)
    _register_blueprints(app)

    if app.config.get("AUTO_CREATE_DATABASE"):
        create_all()

    @app.get("/health")
    def healthcheck() -> tuple[dict, int]:
        return {"status": "ok"}, 200

    @app.teardown_appcontext
    def shutdown_session(_: BaseException | None) -> None:
        remove_session()

    return app


def _register_blueprints(app: Flask) -> None:
    from src.auth.routes import auth_blueprint
    from src.categories.routes import categories_blueprint
    from src.transactions.routes import transactions_blueprint

    app.register_blueprint(auth_blueprint, url_prefix="/auth")
    app.register_blueprint(categories_blueprint, url_prefix="/categories")
    app.register_blueprint(transactions_blueprint, url_prefix="/transactions")


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(DomainError)
    def handle_domain_error(error: DomainError):
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        return jsonify({"error": error.name, "message": error.description}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        if app.config.get("TESTING"):
            raise error
        return jsonify({"error": "InternalServerError", "message": str(error)}), 500


def _register_cors(app: Flask) -> None:
    allowed_origins = set(app.config.get("CORS_ALLOWED_ORIGINS", []))
    allowed_headers = ", ".join(app.config.get("CORS_ALLOWED_HEADERS", []))
    allowed_methods = ", ".join(app.config.get("CORS_ALLOWED_METHODS", []))

    @app.after_request
    def add_cors_headers(response):
        request_origin = request.headers.get("Origin")

        if request_origin in allowed_origins:
            response.headers["Access-Control-Allow-Origin"] = request_origin
            response.headers["Access-Control-Allow-Headers"] = allowed_headers
            response.headers["Access-Control-Allow-Methods"] = allowed_methods
            response.headers["Access-Control-Max-Age"] = "600"
            response.vary.add("Origin")

        return response


def _register_jwt_handlers(jwt: JWTManager) -> None:
    @jwt.unauthorized_loader
    def handle_missing_token(message: str):
        return jsonify({"error": "Unauthorized", "message": message}), 401

    @jwt.invalid_token_loader
    def handle_invalid_token(message: str):
        return jsonify({"error": "InvalidToken", "message": message}), 401

    @jwt.expired_token_loader
    def handle_expired_token(_jwt_header, _jwt_payload):
        return jsonify({"error": "TokenExpired", "message": "Token has expired."}), 401


def _swagger_template() -> dict:
    return {
        "swagger": "2.0",
        "info": {
            "title": "Financial Control API",
            "version": "1.0.0",
            "description": "API for personal financial control.",
        },
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "JWT Authorization header using Bearer <token>",
            }
        },
    }


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000)
