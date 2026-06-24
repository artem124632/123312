# ОСН «ЧЕРЕП» — сайт клана

Flask-сайт клана с админ панелью.

## Локальный запуск

```bash
pip install -r requirements.txt
python app.py
```

Открой http://localhost:5000

## Админ панель

- URL: `/admin` (логин через `/admin/login`)
- Пароль по умолчанию: `oearh2026`
- Можно поменять через переменную окружения `ADMIN_PASSWORD`

## Деплой на Railway

1. Зарегистрируйся на https://railway.app
2. Нажми **New Project → Deploy from GitHub repo** (или загрузить zip через CLI)
3. Railway сам определит Python через `requirements.txt` + `Procfile`
4. В **Variables** добавь:
   - `ADMIN_PASSWORD` = `oearh2026` (или свой пароль)
   - `SECRET_KEY` = любая длинная случайная строка
5. Деплой запустится автоматически. Railway выдаст домен вида `*.up.railway.app`
6. Зайди на `https://твой-домен/admin` чтобы открыть админ панель

### Через Railway CLI

```bash
npm i -g @railway/cli
railway login
railway init
railway up
railway variables set ADMIN_PASSWORD=oearh2026 SECRET_KEY=$(openssl rand -hex 32)
```

## Переменные окружения

| Переменная | Описание | По умолчанию |
|---|---|---|
| `ADMIN_PASSWORD` | Пароль для входа в админку | `oearh2026` |
| `SECRET_KEY` | Секрет для сессий Flask | поменяй на проде |
| `PORT` | Порт (Railway задаёт сам) | `5000` |
| `DB_PATH` | Путь к SQLite БД | `clan.db` рядом с app.py |

## Файлы

- `app.py` — Flask приложение
- `templates/` — HTML шаблоны
- `static/style.css` — стили (тёмная тема, красные акценты)
- `Procfile`, `railway.json`, `runtime.txt` — конфиги для Railway
