"""
============================================================
    Archivo: db.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Configura la base de datos usando Flask-SQLAlchemy
                 y Flask-Migrate. Proporciona funciones auxiliares
                 para obtener sesiones y manejar transacciones.
    Autor: [Tu Nombre]
    Fecha de creación: [YYYY-MM-DD]
    Última modificación: [YYYY-MM-DD]
============================================================
"""
import os
from contextlib import contextmanager
from datetime import datetime
from sqlalchemy import create_engine, event
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import scoped_session, sessionmaker
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()

_session_factory = None
Session = None


def init_db(app, engine=None):
    """
    Inicializa la base de datos y migraciones.
    Si se pasa 'engine', se usa para el session_scope.
    """
    db.init_app(app)
    migrate.init_app(app, db)

    global _session_factory, Session

    if engine is None:
        engine = db.engine

    _session_factory = sessionmaker(bind=engine)
    Session = scoped_session(_session_factory)

    @app.teardown_appcontext
    def shutdown_session(exception=None):
        if Session:
            Session.remove()


@contextmanager
def session_scope():
    """Context manager para sesiones con commit/rollback automático."""
    if Session is None:
        raise RuntimeError("Session not initialized. Call init_db(app) first.")
    session = Session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def create_db_engine_from_config(config):
    """
    Crea un engine SQLAlchemy con pool y timeouts configurables desde config.
    """
    db_url = str(config.DATABASE_URL)
    if not db_url:
        raise ValueError("DATABASE_URL must be set in configuration")

    if not config.SQLALCHEMY_ENGINE_OPTIONS:
        return create_engine(db_url, future=True)

    pool_size = getattr(config, "DB_POOL_SIZE", 5)
    max_overflow = getattr(config, "DB_MAX_OVERFLOW", 10)
    pool_timeout = getattr(config, "DB_POOL_TIMEOUT", 30)

    engine = create_engine(
        db_url,
        pool_size=pool_size,
        max_overflow=max_overflow,
        pool_timeout=pool_timeout,
        future=True,
    )
    return engine


# Eventos opcionales para timestamps automáticos
@event.listens_for(db.Model, "before_insert", propagate=True)
def before_insert(mapper, connection, target):
    if hasattr(target, "created_at") and not getattr(target, "created_at"):
        target.created_at = datetime.utcnow()
    if hasattr(target, "updated_at"):
        target.updated_at = datetime.utcnow()


@event.listens_for(db.Model, "before_update", propagate=True)
def before_update(mapper, connection, target):
    if hasattr(target, "updated_at"):
        target.updated_at = datetime.utcnow()
