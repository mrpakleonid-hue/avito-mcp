# avito-mcp

MCP-сервер для работы с API Авито бизнес-профиля «Юрист Кредит».

Переменные окружения (задаются в Render, в коде их нет):

- `AVITO_CLIENT_ID`, `AVITO_CLIENT_SECRET` — ключи с avito.ru/professionals/api
- `MCP_SECRET` — случайная строка 24+ символов; адрес коннектора: `https://<сервис>.onrender.com/<MCP_SECRET>/mcp`

Запуск: `pip install -r requirements.txt && python server.py`
