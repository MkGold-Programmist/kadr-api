// Хранилище Redux. Положи файл в src/store/store.js
import { configureStore } from '@reduxjs/toolkit'
import auth from './authSlice'
import movies from './moviesSlice'

export const store = configureStore({ reducer: { auth, movies } })
