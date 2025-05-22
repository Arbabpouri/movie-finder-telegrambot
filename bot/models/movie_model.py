from sqlalchemy.orm import Mapped, mapped_column
from settings.database import Base


class MovieModel(Base):
    __tablename__ = "movies"
    url: Mapped[str]
    msg_id: Mapped[int]

class MovieInfoModel(Base):
    __tablename__ = "movie_info"
    name: Mapped[str]
    year: Mapped[int] = mapped_column(nullable=True, default=None)
    discription: Mapped[str]
