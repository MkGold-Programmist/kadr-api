# Кадр: API для макета №2

Готовый бэкенд для фронтенда на React и Redux: регистрация, вход, фильмы, поиск, фильтр, сортировка, страницы, сводка, рецензии, загрузка картинок.

## Как пользоваться

API работает в интернете, запускать ничего не нужно. Открой его адрес в браузере: появится Swagger. Под каждым запросом там есть готовый пример на Redux Toolkit.

1. Поставь библиотеки: `npm install @reduxjs/toolkit react-redux react-router-dom`
2. Скопируй в свой проект файлы из папки `react/`.
3. Создай файл `.env` с адресом API: `VITE_API_URL=https://АДРЕС-API`
4. Подключи `store` через `<Provider>` и вызывай запросы:

```jsx
import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchMovies } from './store/moviesSlice'

function List() {
  const dispatch = useDispatch()
  const { list, listStatus, listError } = useSelector((s) => s.movies)

  useEffect(() => { dispatch(fetchMovies()) }, [dispatch])

  if (listStatus === 'failed') return <p>{listError.message}</p>
  if (listStatus !== 'succeeded') return <p>Загрузка...</p>
  return list.items.map((item) => <p key={item.id}>{item.title}</p>)
}
```

Для списка сначала нужно войти: `await dispatch(login({ email, password })).unwrap()`.

Как собрать каждый экран макета, с размерами, цветами и кодом, написано в **[ПОДСКАЗКИ.md](ПОДСКАЗКИ.md)**.

## Аккаунт с готовыми данными

`alina@example.com` / `alina12345`: 24 записи, как в макете. Он общий для всех, поэтому в нём только смотри. Для создания, изменения и удаления зарегистрируй свой аккаунт.

## Запросы

| Метод | Адрес | Что делает | Вызов в Redux |
|---|---|---|---|
| POST | `/auth/register` | регистрация, сразу отдаёт токен | `register` |
| POST | `/auth/login` | вход | `login` |
| GET | `/me` | кто вошёл | `loadMe` |
| PATCH | `/me` | имя, почта, пароль | `updateMe` |
| GET | `/movies?q=&category=&sort=&page=` | список (ещё есть `status` и `limit`) | `fetchMovies` |
| GET | `/movies/stats` | цифры и график | `fetchStats` |
| GET | `/movies/:id` | одна запись, внутри `reviews` | `fetchMovie` |
| POST | `/movies` | создать | `createMovie` |
| PATCH | `/movies/:id` | изменить | `updateMovie` |
| DELETE | `/movies/:id` | удалить | `deleteMovie` |
| POST | `/movies/:id/reviews` | написать рецензию | `addReview` |
| POST | `/upload` | загрузить картинку | `uploadImage` |

Все запросы, кроме регистрации и входа, требуют заголовок `Authorization: Bearer <token>`. Файл `api.js` добавляет его сам.

## База данных

```
users ──< movies ──< reviews
  └────────────────────<
```

| Таблица | Колонки |
|---|---|
| `users` | id, name, email, password_hash, created_at |
| `movies` | id, user_id, title, subtitle, category, status, date, amount, description, image_url, planned_at, updated_at |
| `reviews` | id, movie_id, user_id, text, created_at |

Что значат общие имена колонок в этом проекте:

| Колонка | Поле в макете | Значения |
|---|---|---|
| title | Название | обязательно, до 120 символов |
| subtitle | Режиссёр | |
| category | Жанр | Драма, Фантастика, Комедия, Триллер |
| status | Статус | Смотрю, Просмотрен, В планах, Брошен |
| date | Дата просмотра | ГГГГ-ММ-ДД |
| amount | Минут | целое число |
| description | Описание | до 500 символов |
| planned_at | «Пересмотреть» | ГГГГ-ММ-ДД |

Колонок `planned_at` и `updated_at` нет на экране «00 Задание». Они нужны, чтобы собрать плитку «Пересмотреть 14 февраля» и надпись «Последняя правка: 13 января». Есть ещё служебная таблица `images` для загруженных картинок. Полная схема лежит в `schema.sql`.

## Для владельца API

Стек: FastAPI, SQLAlchemy, PostgreSQL. Хостинг: Vercel.

1. Подключи репозиторий к проекту на Vercel.
2. В проекте открой **Storage**, создай базу **Neon** и подключи её. Переменная `DATABASE_URL` появится сама.
3. Нажми **Redeploy**. Таблицы и готовые записи создадутся сами.

Без базы новые записи будут пропадать. У «Кадра» и «Вкусно» должны быть **разные** базы: в обеих есть таблица `users`.
