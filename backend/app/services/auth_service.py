import uuid
import logging
from typing import Tuple, Optional
from sqlalchemy.orm import Session
from app.models.learning_path import UserModel

logger = logging.getLogger("mvp")


def create_anonymous_user(db: Session) -> Tuple[str, int]:
    user_uuid = str(uuid.uuid4())
    user = UserModel(uuid=user_uuid, is_anonymous=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info("Anonymous user created", extra={"user_uuid": user_uuid[:8]})
    return user_uuid, user.id


def get_user_id_by_uuid(db: Session, user_uuid: str) -> Optional[int]:
    user = db.query(UserModel).filter(UserModel.uuid == user_uuid).first()
    return user.id if user else None
