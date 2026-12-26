"""Фильмы: список, сводка, просмотр, создание, изменение, удаление, рецензии."""

import datetime as dt
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import func, or_, select

from ..config import PAGE_SIZE
from ..models import Movie, Review
from ..schemas import (
    Category,
    ErrorOut,
    FormErrorOut,
    MovieCreate,
    MovieDetail,
    MovieList,
    MovieStats,
    MovieUpdate,
    ReviewIn,
    ReviewOut,
    Status,
)
from ..security import DB, CurrentUser

router = APIRouter(prefix="/movies", tags=["3. Фильмы"], responses={401: {"model": ErrorOut}})

NOT_FOUND = {404: {"model": ErrorOut, "description": "Нет такого фильма или он чужой"}}
BAD_FORM = {422: {"model": FormErrorOut, "description": "Ошибки в полях формы"}}

SORTS = {
    "new": (Movie.id.desc(),),
    "old": (Movie.id.asc(),),
    "title": (func.lower(Movie.title), Movie.id),
    "date": (Movie.date.desc().nulls_last(), Movie.id.desc()),
    "amount": (Movie.amount.desc().nulls_last(), Movie.id.desc()),
}


def get_own(db: DB, user_id: int, movie_id: int) -> Movie:
    """Фильм ищем сразу вместе с владельцем: чужая запись выглядит как несуществующая."""
    movie = db.scalar(select(Movie).where(Movie.id == movie_id, Movie.user_id == user_id))
    if movie is None:
        raise HTTPException(404, "Фильм не найден")
    return movie


@router.get("", response_model=MovieList, summary="Список с поиском, фильтром, сортировкой и страницами", responses=BAD_FORM)
def list_movies(
    user: CurrentUser,
    db: DB,
    q: Annotated[str, Query(max_length=100, description="Поиск по названию и режиссёру, регистр не важен")] = "",
    category: Annotated[Category | Literal[""], Query(description="Жанр. Пусто = кнопка «Все»")] = "",
    status: Annotated[Status | Literal[""], Query(description="Статус. Пусто = любой")] = "",
    sort: Annotated[
        Literal["new", "old", "title", "date", "amount"],
        Query(description="new «Сначала новые», old «Сначала старые», title «По названию», "
              "date «По дате просмотра», amount «По длительности»"),
    ] = "new",
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=50, description="Сколько записей на странице")] = PAGE_SIZE,
):
    """**Экран 03.** Первый фильм из `items` рисуй большой карточкой, остальные семь маленькими.

    Если страницы с таким номером уже нет (удалили последний фильм), придёт последняя существующая.
    """
    where = [Movie.user_id == user.id]
    if text := q.strip().lower():
        where.append(or_(
            func.lower(Movie.title).contains(text, autoescape=True),
            func.lower(Movie.subtitle).contains(text, autoescape=True),
        ))
    if category:
        where.append(Movie.category == category)
    if status:
        where.append(Movie.status == status)

    total = db.scalar(select(func.count()).select_from(Movie).where(*where))
    pages = max(1, -(-total // limit))
    page = min(page, pages)
    start = (page - 1) * limit
    items = db.scalars(select(Movie).where(*where).order_by(*SORTS[sort]).limit(limit).offset(start)).all()
    return {
        "items": items,
        "total": total,
        "page": page,
        "pages": pages,
        "range_from": start + 1 if items else 0,
        "range_to": start + len(items),
    }


@router.get("/stats", response_model=MovieStats, summary="Цифры и график")
def movie_stats(
    user: CurrentUser,
    db: DB,
    as_of: Annotated[
        dt.date | None, Query(description="Считать до этого дня. Без него: до последнего просмотра в коллекции")
    ] = None,
):
    """**Экраны 03, 04 и 08:** плитки, полоска «Просмотрено 17 из 24» и график.

    Период считается от последнего просмотра, а не от сегодня: так график не пустеет, если неделю
    ничего не смотреть. Нужен счёт от сегодня? Передай `as_of` с сегодняшней датой.
    """
    by_status = {"Смотрю": 0, "Просмотрен": 0, "В планах": 0, "Брошен": 0}
    by_category = {"Драма": 0, "Фантастика": 0, "Комедия": 0, "Триллер": 0}
    rows = db.execute(
        select(Movie.status, Movie.category, func.count())
        .where(Movie.user_id == user.id)
        .group_by(Movie.status, Movie.category)
    )
    for status, category, count in rows:
        by_status[status] += count
        if category:
            by_category[category] += count
    total = sum(by_status.values())
    done = total - by_status["В планах"]

    watched = (Movie.user_id == user.id, Movie.status == "Просмотрен", Movie.date.is_not(None))
    if as_of is None:
        as_of = db.scalar(select(func.max(Movie.date)).where(*watched)) or dt.date.today()
    first_day = as_of - dt.timedelta(days=48)
    minutes_by_day = dict(
        db.execute(
            select(Movie.date, func.coalesce(func.sum(Movie.amount), 0))
            .where(*watched, Movie.date.between(first_day, as_of))
            .group_by(Movie.date)
        ).all()
    )

    def minutes(start: dt.date, end: dt.date) -> int:
        return sum(m for day, m in minutes_by_day.items() if start <= day <= end)

    chart = []
    for i in range(7):
        start = first_day + dt.timedelta(weeks=i)
        end = start + dt.timedelta(days=6)
        value = minutes(start, end)
        chart.append({"label": str(i + 1), "date_from": start, "date_to": end,
                      "minutes": value, "hours": round(value / 60, 1)})
    last, before = chart[-1]["minutes"], chart[-2]["minutes"]
    return {
        "total": total,
        "hours_month": round(minutes(as_of - dt.timedelta(days=29), as_of) / 60),
        "planned": by_status["В планах"],
        "progress": {"done": done, "total": total, "percent": round(done * 100 / total) if total else 0},
        "chart": chart,
        "change_percent": round((last - before) * 100 / before) if before else None,
        "by_status": by_status,
        "by_category": by_category,
        "as_of": as_of,
    }


@router.get("/{movie_id}", response_model=MovieDetail, summary="Один фильм с рецензиями", responses=NOT_FOUND)
def get_movie(movie_id: int, user: CurrentUser, db: DB):
    """**Экраны 04 и 06.** Рецензии уже внутри, отдельный запрос не нужен."""
    return get_own(db, user.id, movie_id)


@router.post("", response_model=MovieDetail, status_code=201, summary="Добавить фильм", responses=BAD_FORM)
def create_movie(data: MovieCreate, user: CurrentUser, db: DB):
    """**Экран 05.** Обязательно только `title`. Пустые поля можно отправлять как `""`."""
    movie = Movie(user_id=user.id, **data.model_dump())
    db.add(movie)
    db.commit()
    return movie


@router.patch("/{movie_id}", response_model=MovieDetail, summary="Изменить фильм", responses=NOT_FOUND | BAD_FORM)
def update_movie(movie_id: int, data: MovieUpdate, user: CurrentUser, db: DB):
    """**Экран 06.** Можно прислать одно поле, остальные не изменятся."""
    movie = get_own(db, user.id, movie_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(movie, field, value)
    db.commit()
    return movie


@router.delete("/{movie_id}", status_code=204, summary="Удалить фильм", responses=NOT_FOUND)
def delete_movie(movie_id: int, user: CurrentUser, db: DB):
    """**Экран 07.** Рецензии удалятся вместе с фильмом. Ответ пустой (204): не вызывай `res.json()`."""
    db.delete(get_own(db, user.id, movie_id))
    db.commit()


@router.post(
    "/{movie_id}/reviews",
    response_model=ReviewOut,
    status_code=201,
    summary="Написать рецензию",
    responses=NOT_FOUND | BAD_FORM,
)
def add_review(movie_id: int, data: ReviewIn, user: CurrentUser, db: DB):
    """**Экран 04**, поле «Написать рецензию». Ответ добавь в конец списка на экране."""
    get_own(db, user.id, movie_id)
    review = Review(movie_id=movie_id, user_id=user.id, text=data.text)
    db.add(review)
    db.commit()
    return review
