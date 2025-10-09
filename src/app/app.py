"""
============================================================
    Archivo: app.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Crea el objeto Flask, configura la app,
                 inicializa la base de datos, registra
                 namespaces y blueprints, y maneja logging
                 por tipo de ambiente.
    Autor: [Tu Nombre]
    Fecha de creación: [YYYY-MM-DD]
    Última modificación: [YYYY-MM-DD]
============================================================
"""
import os
from datetime import datetime
import logging
from logging.handlers import RotatingFileHandler

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, verify_jwt_in_request, create_access_token
from flask_restx import Api
from sqlalchemy.exc import OperationalError
from sqlalchemy import text

from .db import db, create_db_engine_from_config, init_db
from . import configs, models, cli
from .routes import employees, procedure, record, client

try:
    from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
except ImportError:
    Counter = Histogram = generate_latest = CONTENT_TYPE_LATEST = None

# -----------------------------
# Configuración de Swagger JWT
# -----------------------------
authorizations = {
    "JWT": {
        "type": "apiKey",
        "in": "header",
        "name": "Authorization",
        "description": "Agrega el token JWT aquí: 'Bearer <token>'"
    }
}

# -----------------------------
# Función principal
# -----------------------------


def create_app(config_name: str = None) -> Flask:
    """Crea y configura la aplicación Flask"""
    app = Flask(__name__)

    # -----------------------------
    # Configuración de la app
    # -----------------------------
    if not config_name:
        config_name = os.getenv("APP_CONFIG", "development")

    settings = configs.get_settings(config_name)
    app.config.from_mapping(vars(settings))
    app.config["JWT_SECRET_KEY"] = settings.SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = str(settings.DATABASE_URL)
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # -----------------------------
    # Logging: Consola + Archivo
    # -----------------------------
    _configure_logging(app, config_name)

    # -----------------------------
    # Inicialización extensiones
    # -----------------------------
    jwt = JWTManager(app)
    init_db(app, engine=create_db_engine_from_config(settings))
    CORS(app)

    # -----------------------------
    # Registro de Namespaces / API
    # -----------------------------
    api = Api(
        app,
        version="1.0",
        title="API Clínica",
        description="API REST para clínica",
        authorizations=authorizations,
        security="JWT",
        doc="/swagger"
    )
    api.add_namespace(client.api, path="/clients")
    api.add_namespace(employees.api, path="/employees")
    api.add_namespace(procedure.api, path="/procedures")
    api.add_namespace(record.api, path="/records")

    # -----------------------------
    # JWT global error handler
    # -----------------------------
    from flask_jwt_extended.exceptions import JWTExtendedException

    def handle_jwt_errors(e):
        app.logger.warning(f"[JWT Error] {e}")
        return jsonify({"error": "JWT error", "msg": str(e)}), 401

    app.register_error_handler(JWTExtendedException, handle_jwt_errors)

    # -----------------------------
    # Healthcheck
    # -----------------------------
    @app.route("/health", methods=["GET"])
    def health():
        try:
            with db.session.begin():
                db.session.execute(text("SELECT 1"))
            return jsonify({"status": "ok"}), 200
        except OperationalError:
            app.logger.error("Database unreachable")
            return jsonify({"status": "error", "db": "unreachable"}), 500

    # -----------------------------
    # Login de usuario
    # -----------------------------
    @app.route("/login", methods=["POST"])
    def login():
        """
        Login de usuario. Retorna JWT si las credenciales son correctas.
        {
            "email": "admin@example.com",
            "password": "MiPassword123"
        }
        """
        data = request.get_json()
        if not data or "email" not in data or "password" not in data:
            app.logger.warning("Login attempt missing fields")
            return jsonify({"error": "Faltan campos"}), 400

        email = data["email"]
        password = data["password"]

        user = models.Employee.query.filter_by(
            email=email, is_active=True).first()
        if not user or not user.check_password(password):
            app.logger.warning(f"Invalid login attempt for email: {email}")
            return jsonify({"error": "Credenciales incorrectas"}), 401

        token = create_access_token(
            identity=user.email,
            additional_claims={"role": user.role, "id": user.id}
        )
        app.logger.info(f"User logged in: {email}")
        return jsonify({"access_token": token}), 200

    # -----------------------------
    # Error Handlers generales
    # -----------------------------
    @app.errorhandler(404)
    def not_found(error):
        app.logger.warning(f"404 Not Found: {request.path}")
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"500 Internal Server Error: {error}")
        return jsonify({"error": "Internal server error"}), 500

    # -----------------------------
    # Interceptor JWT
    # -----------------------------
    @app.before_request
    def intercept_jwt():
        """Verifica JWT en todas las rutas excepto whitelist"""
        whitelist = ("/swagger", "/swagger.json", "/doc",
                     "/static", "/favicon.ico", "/health", "/login")
        if any(request.path.startswith(p) for p in whitelist):
            return
        try:
            verify_jwt_in_request()
        except Exception as e:
            app.logger.warning(f"JWT verification failed: {e}")
            return jsonify({"error": "JWT error", "msg": str(e)}), 401

    # -----------------------------
    # Métricas Prometheus (opcional)
    # -----------------------------
    if not app.config.get("TESTING", False) and Counter:
        _setup_prometheus_metrics(app)

    # -----------------------------
    # Inicialización DB y admin (dev/testing)
    # -----------------------------
    if config_name.lower() in ("development", "testing"):
        _setup_dev_environment(app)

    # -----------------------------
    # CLI
    # -----------------------------
    cli.register_cli_commands(app)

    return app


# =============================
# Funciones auxiliares privadas
# =============================
def _configure_logging(app, config_name: str):
    """Configura logging según ambiente"""
    formatter = logging.Formatter(
        '{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
    )

    # Consola
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    app.logger.addHandler(console_handler)

    # Archivo rotativo solo en dev/prod
    if config_name.lower() != "testing":
        os.makedirs("log", exist_ok=True)
        file_handler = RotatingFileHandler(
            f"log/{datetime.now().strftime('%Y-%m-%d_%H-%M')}.log",
            maxBytes=10240,
            backupCount=3
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        app.logger.addHandler(file_handler)

    app.logger.setLevel(logging.INFO)
    app.logger.info(f"✅ Logging configured for environment: {config_name}")


def _setup_dev_environment(app):
    """Crea tablas y usuario admin por defecto en desarrollo/testing"""
    with app.app_context():
        db.create_all()
        app.logger.info("Tablas creadas automáticamente con db.create_all()")

        # Usuario admin
        admin_email = "admin@example.com"
        existing_admin = models.Employee.query.filter_by(
            email=admin_email).first()
        if not existing_admin:
            default_admin = models.Employee(
                first_name="Admin",
                last_name="User",
                email=admin_email,
                phone="+1234567890",
                role="admin",
                hired_date=datetime.utcnow().date()
            )
            default_admin.set_password("MiPassword123")
            db.session.add(default_admin)
            db.session.commit()
            app.logger.info(f"Usuario admin creado: {admin_email}")
        else:
            app.logger.info(f"Usuario admin ya existe: {admin_email}")


def _setup_prometheus_metrics(app):
    """Configura métricas Prometheus para requests"""
    REQUEST_COUNT = Counter(
        "flask_requests_total", "Total HTTP requests",
        ["method", "endpoint", "http_status"]
    )
    REQUEST_LATENCY = Histogram(
        "flask_request_latency_seconds", "HTTP request latency",
        ["method", "endpoint"]
    )

    @app.before_request
    def before_request_metrics():
        if REQUEST_LATENCY:
            request._prometheus_timer = REQUEST_LATENCY.labels(
                method=request.method, endpoint=request.endpoint or "unknown"
            ).time()
            request._prometheus_timer.__enter__()

    @app.after_request
    def after_request_metrics(response):
        if Counter:
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.endpoint or "unknown",
                http_status=response.status_code
            ).inc()
        timer = getattr(request, "_prometheus_timer", None)
        if timer:
            timer.__exit__(None, None, None)
        return response

    @app.route("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
