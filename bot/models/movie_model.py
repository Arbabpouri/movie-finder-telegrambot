from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Integer
from settings.database import Base


class MovieModel(Base):
    __tablename__ = "movies"
    url: Mapped[str]
    msg_id: Mapped[int]

    movie_info_id: Mapped[int] = mapped_column(ForeignKey('movie_info.id'), nullable=True, default=None)
    movie_info: Mapped["MovieInfoModel"] = relationship('MovieInfoModel')


class MovieInfoModel(Base):
    __tablename__ = "movie_info"
    name: Mapped[str]
    year: Mapped[int] = mapped_column(Integer, nullable=True, default=None)
    discription: Mapped[str]
