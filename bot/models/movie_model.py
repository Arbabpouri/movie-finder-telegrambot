from sqlalchemy.orm import Mapped
from settings.database import Base


class MovieModel(Base):
    __tablename__ = "movies"
    url: Mapped[str]
    msg_id: Mapped[int]
