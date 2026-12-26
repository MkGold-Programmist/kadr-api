"""Таблицы базы. Колонки взяты с экрана «00 Задание» макета «Кадр».

users ──< movies ──< reviews
  └──────────────────<
"""

import datetime as dt

from sqlalchemy import Date, DateTime, ForeignKey, Index, Integer, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None, microsecond=0)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)


class Movie(Base):
    __tablename__ = "movies"
    # Каждый запрос начинается с user_id, поэтому и индексы начинаются с него.
    __table_args__ = (
        Index("ix_movies_user_new", "user_id", "id"),
        Index("ix_movies_user_category", "user_id", "category"),
        Index("ix_movies_user_status_date", "user_id", "status", "date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(120))  # Название
    subtitle: Mapped[str | None] = mapped_column(String(120))  # Режиссёр
    category: Mapped[str | None] = mapped_column(String(40))  # Жанр
    status: Mapped[str] = mapped_column(String(40), default="В планах")  # Статус
    date: Mapped[dt.date | None] = mapped_column(Date)  # Дата просмотра
    amount: Mapped[int | None] = mapped_column(Integer)  # Минут
    description: Mapped[str | None] = mapped_column(Text)  # Описание
    image_url: Mapped[str | None] = mapped_column(String(500))  # Обложка
    # Этих двух колонок нет на экране «00 Задание», но без них не собрать макет:
    planned_at: Mapped[dt.date | None] = mapped_column(Date)  # плитка «Пересмотреть 14 февраля»
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)  # «Последняя правка»

    reviews: Mapped[list["Review"]] = relationship(
        order_by="Review.id", cascade="all, delete-orphan", passive_deletes=True
    )


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (Index("ix_reviews_movie", "movie_id", "id"), Index("ix_reviews_user", "user_id"))

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    text: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)

    user: Mapped[User] = relationship(lazy="joined", innerjoin=True)

    @property
    def author(self) -> str:
        return self.user.name


class Image(Base):
    """Служебная таблица: загруженные картинки. Лежат в базе, потому что на хостинге файлы не сохраняются."""

    __tablename__ = "images"

    name: Mapped[str] = mapped_column(String(40), primary_key=True)
    data: Mapped[bytes] = mapped_column(LargeBinary)
