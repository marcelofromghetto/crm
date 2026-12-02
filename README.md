# Практика — CRM для частных специалистов

Проект развивается из кликабельного HTML-прототипа в SaaS-приложение.

## Стек

- `frontend/` — React, TypeScript, Vite;
- `backend/` — Python, Django, Django REST Framework;
- PostgreSQL задаётся через `DATABASE_URL`; локально без переменной используется SQLite.

## Возможности основы

- авторизация на Django-сессиях и CSRF-защита;
- изоляция клиентов, встреч, платежей и заметок по владельцу;
- отдельная модель приватных заметок психолога;
- создание встречи автоматически создаёт ожидающую оплату;
- недельный доход считается только по полученным платежам.

## Локальный запуск

### Backend

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py makemigrations crm
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```

### Frontend

В другом терминале:

```powershell
cd frontend
npm install
npm run dev
```

Откройте адрес Vite, указанный в терминале, и войдите под Django-пользователем. Прокси Vite перенаправляет `/api` на локальный Django-сервер.

Для PostgreSQL задайте `DATABASE_URL`, например `postgresql://user:password@localhost:5432/praktika`, а для развёртывания обязательно задайте собственный `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` и `DJANGO_CSRF_TRUSTED_ORIGINS`.

`index.html` в корне пока сохраняет предыдущий автономный прототип для сравнения.

