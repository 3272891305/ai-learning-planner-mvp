import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings

logger = logging.getLogger("mvp")

try:
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    logger.info("Database engine created", extra={"mod": "db"})
except SQLAlchemyError as e:
    logger.exception("Failed to create database engine")
    engine = None
    SessionLocal = None


class Base(DeclarativeBase):
    pass


def get_db():
    if SessionLocal is None:
        raise RuntimeError("系统暂时不可用")
    db = SessionLocal()
    try:
        yield db
    except SQLAlchemyError:
        logger.exception("Database operation failed")
        raise RuntimeError("系统暂时不可用")
    finally:
        db.close()
