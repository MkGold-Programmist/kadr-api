"""Подсказки для фронтенда: примеры на Redux Toolkit, которые видны в Swagger под каждым запросом."""

# (метод, адрес): пример кода
EXAMPLES = {
    ('post', '/auth/register'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
await dispatch(register({ name, email, password })).unwrap()
navigate('/')
```

**Сам запрос** (уже есть в `authSlice.js`):

```js
export const register = createAsyncThunk('auth/register', async (form) => {
  const { token, user } = await api.register(form)
  setToken(token)
  return user
}, options)
```

`409`: почта занята, покажи `err.message` под полем «Почта». `422`: тексты под поля лежат в `err.fields`.""",
    ('post', '/auth/login'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
try {
  await dispatch(login({ email, password })).unwrap()
  navigate('/')
} catch (err) {
  setError(err.message)   // «Неверная почта или пароль»
}
```

**Сам запрос** (уже есть в `authSlice.js`):

```js
export const login = createAsyncThunk('auth/login', async (form) => {
  const { token, user } = await api.login(form)
  setToken(token)          // дальше api.js сам добавляет токен к запросам
  return user
}, options)
```""",
    ('get', '/me'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
// main.jsx, один раз при запуске
if (getToken()) store.dispatch(loadMe())

// в любом компоненте
const user = useSelector((s) => s.auth.user)
```

**Сам запрос** (уже есть в `authSlice.js`):

```js
export const loadMe = createAsyncThunk('auth/loadMe', async (_, { signal }) => {
  return await api.me(signal)
}, options)
```""",
    ('patch', '/me'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
await dispatch(updateMe({ name, email })).unwrap()
await dispatch(updateMe({ current_password, new_password })).unwrap()
```

**Сам запрос** (уже есть в `authSlice.js`):

```js
export const updateMe = createAsyncThunk('auth/updateMe', async (data) => {
  return await api.updateMe(data)
}, options)
```

`400`: текущий пароль неверный. `409`: почта занята.""",
    ('get', '/movies'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
const { filters, list, listStatus } = useSelector((s) => s.movies)

useEffect(() => {
  const request = dispatch(fetchMovies())
  return () => request.abort()          // старый запрос отменяем
}, [dispatch, filters])

// фильтр и страница: список обновится сам
dispatch(setFilters({ category: 'Драма' }))
dispatch(setFilters({ page: 2 }))
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const fetchMovies = createAsyncThunk('movies/fetchMovies', async (_, { getState, signal }) => {
  return await api.list(getState().movies.filters, signal)
}, options)
```""",
    ('get', '/movies/stats'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
const stats = useSelector((s) => s.movies.stats)

useEffect(() => { dispatch(fetchStats()) }, [dispatch])

if (!stats) return <Loader />
return stats.chart.map((point) => <Bar key={point.label} value={point.minutes} />)
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const fetchStats = createAsyncThunk('movies/fetchStats', async (_, { signal }) => {
  return await api.stats(signal)
}, options)
```

После создания, изменения и удаления вызови `fetchStats` ещё раз.""",
    ('get', '/movies/{movie_id}'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
const { id } = useParams()
const { current, currentStatus, currentError } = useSelector((s) => s.movies)

useEffect(() => {
  const request = dispatch(fetchMovie(id))
  return () => request.abort()
}, [id, dispatch])

if (currentStatus === 'failed') return <p>{currentError.message}</p>
if (!current) return <Loader />
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const fetchMovie = createAsyncThunk('movies/fetchMovie', async (id, { signal }) => {
  return await api.get(id, signal)
}, options)
```""",
    ('post', '/movies'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
try {
  const item = await dispatch(createMovie(form)).unwrap()
  navigate(`/movies/${item.id}`)
} catch (err) {
  setErrors(err.fields)   // { title: 'Заполните это поле' }
}
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const createMovie = createAsyncThunk('movies/createMovie', async (data) => {
  return await api.create(data)
}, options)
```""",
    ('patch', '/movies/{movie_id}'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
await dispatch(updateMovie({ id, changes: { amount: 95 } })).unwrap()
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const updateMovie = createAsyncThunk('movies/updateMovie', async ({ id, changes }) => {
  return await api.update(id, changes)
}, options)
```""",
    ('delete', '/movies/{movie_id}'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
await dispatch(deleteMovie(id)).unwrap()
navigate('/', { replace: true })
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const deleteMovie = createAsyncThunk('movies/deleteMovie', async (id) => {
  await api.remove(id)     // ответ пустой, поэтому возвращаем id сами
  return id
}, options)
```""",
    ('post', '/movies/{movie_id}/reviews'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
await dispatch(addReview({ id, text })).unwrap()
setText('')               // новая запись уже в current.reviews
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const addReview = createAsyncThunk('movies/addReview', async ({ id, text }) => {
  return await api.addReview(id, text)
}, options)
```""",
    ('post', '/upload'): """

### Как вызвать в Redux

**В компоненте:**

```jsx
async function pickImage(e) {
  const file = e.target.files[0]
  if (!file) return
  const image_url = await dispatch(uploadImage(file)).unwrap()
  setForm((f) => ({ ...f, image_url }))
}

<img src={imageSrc(form.image_url)} />
```

**Сам запрос** (уже есть в `moviesSlice.js`):

```js
export const uploadImage = createAsyncThunk('movies/uploadImage', async (file) => {
  const { image_url } = await api.uploadImage(file)
  return image_url
}, options)
```

Хостинг принимает запросы до 4,5 МБ, поэтому проверяй размер файла до отправки.""",
}

DESCRIPTION = """Готовый API для макета **№2 «Кадр»**. Он уже работает в интернете, запускать сервер не нужно.

Адрес API: `https://АДРЕС-API`

## Быстрый старт на Redux

**1.** Поставь библиотеки:

```bash
npm install @reduxjs/toolkit react-redux react-router-dom
```

**2.** Скопируй готовые файлы. Адрес API в них уже вписан:

| Файл | Куда положить | Что внутри |
|---|---|---|
| [api.js](https://АДРЕС-API/files/api.js) | `src/api/` | все запросы и токен |
| [store.js](https://АДРЕС-API/files/store.js) | `src/store/` | хранилище Redux |
| [authSlice.js](https://АДРЕС-API/files/authSlice.js) | `src/store/` | вход, регистрация, профиль |
| [moviesSlice.js](https://АДРЕС-API/files/moviesSlice.js) | `src/store/` | фильмы: все действия |
| [format.js](https://АДРЕС-API/files/format.js) | `src/utils/` | даты и числа как в макете |

**3.** Подключи хранилище в `main.jsx`:

```jsx
if (getToken()) store.dispatch(loadMe())   // человек уже входил

createRoot(document.getElementById('root')).render(
  <Provider store={store}><App /></Provider>,
)
```

**4.** Вызывай запросы. Под каждым запросом ниже есть готовый пример.

```jsx
// Показать данные: результат придёт через useSelector
useEffect(() => { dispatch(fetchMovies()) }, [dispatch])
const { list, listStatus } = useSelector((s) => s.movies)

// Дождаться результата: обязательно .unwrap(), иначе ошибка не попадёт в catch
try {
  await dispatch(createMovie(form)).unwrap()
} catch (err) {
  // err.status, err.message, err.fields
}
```

## Что происходит при запросе

| Шаг | Что делает Redux | Что показать на экране |
|---|---|---|
| `pending` | запрос ушёл | загрузку |
| `fulfilled` | ответ в `action.payload` | данные |
| `rejected` | ошибка в `action.error` | текст ошибки и «Повторить» |

## Какой экран что вызывает

| Экран | Вызов |
|---|---|
| 01 Вход | `login` |
| 02 Регистрация | `register` |
| 03 Список | `fetchMovies`, `fetchStats`, `setFilters` |
| 04 Просмотр | `fetchMovie`, `fetchStats`, `addReview` |
| 05 Создание | `uploadImage`, `createMovie` |
| 06 Редактирование | `fetchMovie`, `uploadImage`, `updateMovie` |
| 07 Удаление | `deleteMovie` |
| 08 Профиль | `updateMe`, `fetchStats`, `logout` |

## Коды ошибок

| `err.status` | Что случилось | Что показать |
|---|---|---|
| 0 | нет связи | «Нет связи» и кнопку «Повторить» |
| 401 | не вошёл или сессия закончилась | вход |
| 404 | записи нет или она чужая | «Фильм не найден» |
| 409 | почта занята | `err.message` под полем «Почта» |
| 422 | ошибки в форме | `err.fields` под полями |

## Аккаунт с готовыми данными

`alina@example.com` / `alina12345`: 24 записи, как в макете. Он общий для всех, поэтому в нём только смотри. Для создания, изменения и удаления зарегистрируй свой.

**Попробовать прямо здесь:** открой `POST /auth/login`, нажми **Execute**, скопируй `token`, нажми **Authorize** и вставь его.
"""
