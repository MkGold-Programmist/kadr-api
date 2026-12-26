"""Что API принимает и что отдаёт. Эти описания видны в Swagger."""

import datetime as dt
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, PlainSerializer, field_validator

Category = Literal["Драма", "Фантастика", "Комедия", "Триллер"]
Status = Literal["Смотрю", "Просмотрен", "В планах", "Брошен"]

# Время хранится в UTC. Буква Z нужна, чтобы new Date() в браузере понял это правильно.
UtcTime = Annotated[dt.datetime, PlainSerializer(lambda v: v.isoformat() + "Z", return_type=str)]
Name = Annotated[str, Field(min_length=1, max_length=80, examples=["Алина Ким"])]
Password = Annotated[str, Field(min_length=8, max_length=128, examples=["alina12345"])]


class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- Ошибки ----------
class ErrorOut(BaseModel):
    detail: str = Field(examples=["Проверьте поля формы"])


class FormErrorOut(ErrorOut):
    errors: dict[str, str] = Field(examples=[{"title": "Заполните это поле"}])


# ---------- Пользователь ----------
class RegisterIn(BaseModel):
    """Поле «Повторите пароль» сервер не ждёт: сравни его с паролем в самой форме."""

    name: Name
    email: EmailStr = Field(examples=["new@example.com"])
    password: Password

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, v):
        return v.strip() if isinstance(v, str) else v


class LoginIn(BaseModel):
    email: EmailStr = Field(examples=["alina@example.com"])
    password: str = Field(min_length=1, max_length=128, examples=["alina12345"])


class MeUpdate(BaseModel):
    """Отправляй только то, что меняешь. Для смены пароля нужны оба поля с паролем."""

    model_config = ConfigDict(json_schema_extra={"example": {"name": "Алина Ким"}})

    name: Name | None = None
    email: EmailStr | None = None
    current_password: str | None = Field(None, max_length=128, description="Текущий пароль")
    new_password: Password | None = Field(None, description="Новый пароль, не меньше 8 символов")

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, v):
        return v.strip() if isinstance(v, str) else v


class UserOut(Output):
    id: int
    name: str
    email: str
    created_at: UtcTime


class AuthOut(BaseModel):
    token: str = Field(description="Сохрани в localStorage и отправляй в заголовке Authorization")
    user: UserOut


# ---------- Фильмы ----------
class MovieFields(Input):
    subtitle: str | None = Field(None, max_length=120, description="Режиссёр", examples=["Андрей Тарковский"])
    category: Category | None = Field(None, description="Жанр", examples=["Фантастика"])
    date: dt.date | None = Field(None, description="Дата просмотра, ГГГГ-ММ-ДД", examples=["2027-01-12"])
    amount: int | None = Field(None, ge=0, le=5000, description="Минут", examples=[162])
    description: str | None = Field(None, max_length=500, description="Описание", examples=["О чём фильм"])
    image_url: str | None = Field(
        None, max_length=500, description="Ссылка из ответа POST /upload или адрес https://", examples=[None]
    )
    planned_at: dt.date | None = Field(
        None, description="День для плитки «Пересмотреть», ГГГГ-ММ-ДД", examples=["2027-02-14"]
    )

    @field_validator("*", mode="before")
    @classmethod
    def empty_to_none(cls, v, info):
        """Пустое поле формы приходит как "", для базы это «не заполнено»."""
        if isinstance(v, str) and not v.strip() and info.field_name != "title":
            return None
        return v

    @field_validator("image_url")
    @classmethod
    def check_image(cls, v):
        if v and not v.startswith(("/uploads/", "https://", "http://")):
            raise ValueError("Нужна ссылка из /upload или адрес https://")
        return v


class MovieCreate(MovieFields):
    title: str = Field(min_length=1, max_length=120, description="Название", examples=["Сталкер"])
    status: Status = Field("В планах", description="Статус", examples=["Просмотрен"])

    @field_validator("status", mode="before")
    @classmethod
    def default_status(cls, v):
        return "В планах" if v in (None, "") else v


class MovieUpdate(MovieFields):
    """Отправляй только изменённые поля. null или "" очищает поле (кроме названия и статуса)."""

    model_config = ConfigDict(json_schema_extra={"example": {"status": "Просмотрен", "date": "2027-01-12"}})

    title: str | None = Field(None, min_length=1, max_length=120, description="Название")
    status: Status | None = Field(None, description="Статус")

    @field_validator("title", "status")
    @classmethod
    def not_null(cls, v):
        if v is None:
            raise ValueError("Заполните это поле")
        return v


class MovieOut(Output):
    id: int
    title: str
    subtitle: str | None
    category: str | None
    status: str
    date: dt.date | None
    amount: int | None
    description: str | None
    image_url: str | None
    planned_at: dt.date | None
    updated_at: UtcTime


class ReviewIn(Input):
    text: str = Field(min_length=1, max_length=500, examples=["Лучший звук в кино, который я слышал."])


class ReviewOut(Output):
    id: int
    text: str
    author: str = Field(examples=["Алина Ким"])
    created_at: UtcTime


class MovieDetail(MovieOut):
    reviews: list[ReviewOut]


class MovieList(BaseModel):
    items: list[MovieOut]
    total: int = Field(description="Всего найдено", examples=[24])
    page: int = Field(examples=[1])
    pages: int = Field(description="Сколько кнопок страниц рисовать", examples=[3])
    range_from: int = Field(description="«1» в надписи «1–8 из 24»", examples=[1])
    range_to: int = Field(description="«8» в надписи «1–8 из 24»", examples=[8])


# ---------- Сводка ----------
class Progress(BaseModel):
    done: int = Field(examples=[17])
    total: int = Field(examples=[24])
    percent: int = Field(description="Ширина полоски, %", examples=[71])


class WeekPoint(BaseModel):
    label: str = Field(description="Подпись под столбцом", examples=["1"])
    date_from: dt.date
    date_to: dt.date
    minutes: int
    hours: float


class MovieStats(BaseModel):
    total: int = Field(description="Плитка «фильма в коллекции»", examples=[24])
    hours_month: int = Field(description="Плитка «часов за месяц»: просмотренное за 30 дней", examples=[38])
    planned: int = Field(description="Плитка «в планах»", examples=[7])
    progress: Progress = Field(description="Полоска «Просмотрено 17 из 24»: всё, что уже не «В планах»")
    chart: list[WeekPoint] = Field(description="График «Часов по неделям», 7 недель")
    change_percent: int | None = Field(
        description="Плашка «+12%»: последняя неделя к предыдущей. null, если сравнить не с чем", examples=[12]
    )
    by_status: dict[str, int]
    by_category: dict[str, int]
    as_of: dt.date = Field(description="День, до которого посчитан период")


class UploadOut(BaseModel):
    image_url: str = Field(examples=["/uploads/3f2a.jpg"])
