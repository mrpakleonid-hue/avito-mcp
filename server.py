"""MCP-сервер для работы с API Авито (профиль компании).

Ключи берутся только из переменных окружения:
  AVITO_CLIENT_ID, AVITO_CLIENT_SECRET — из avito.ru/professionals/api
  MCP_SECRET — случайная строка; адрес коннектора: https://<host>/<MCP_SECRET>/mcp
"""
import os
import time
import json
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations

API = "https://api.avito.ru"
CLIENT_ID = os.environ.get("AVITO_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("AVITO_CLIENT_SECRET", "")
SECRET = os.environ.get("MCP_SECRET", "")
PORT = int(os.environ.get("PORT", "8000"))

if len(SECRET) < 24:
    raise SystemExit("MCP_SECRET не задан или слишком короткий (нужно 24+ символов)")

mcp = FastMCP(
    "avito-uristcredit",
    instructions=(
        "Доступ к API Авито бизнес-профиля. Платные действия (продвижение, услуги, "
        "размещение за деньги) и отправку сообщений клиентам выполнять только после "
        "явного согласия владельца в чате."
    ),
    host="0.0.0.0",
    port=PORT,
    streamable_http_path=f"/{SECRET}/mcp",
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)

_token: dict[str, Any] = {"value": None, "exp": 0.0}
_user_id: dict[str, Any] = {"value": None}


async def _get_token(client: httpx.AsyncClient) -> str:
    if _token["value"] and time.time() < _token["exp"] - 300:
        return _token["value"]
    if not CLIENT_ID or not CLIENT_SECRET:
        raise RuntimeError("Не заданы AVITO_CLIENT_ID / AVITO_CLIENT_SECRET в переменных Render")
    r = await client.post(
        f"{API}/token",
        data={
            "grant_type": "client_credentials",
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        },
    )
    r.raise_for_status()
    data = r.json()
    if "access_token" not in data:
        raise RuntimeError(f"Авито не выдал токен: {data}")
    _token["value"] = data["access_token"]
    _token["exp"] = time.time() + int(data.get("expires_in", 86400))
    return _token["value"]


async def _call(method: str, path: str, query: dict | None = None, body: Any = None) -> Any:
    async with httpx.AsyncClient(timeout=60) as client:
        token = await _get_token(client)
        r = await client.request(
            method.upper(),
            f"{API}{path}",
            params=query or None,
            json=body if body is not None else None,
            headers={"Authorization": f"Bearer {token}"},
        )
        try:
            payload = r.json()
        except ValueError:
            payload = r.text
        if r.status_code >= 400:
            return {"http_status": r.status_code, "error": payload}
        return payload


async def _uid() -> int:
    if _user_id["value"] is None:
        me = await _call("GET", "/core/v1/accounts/self")
        if not isinstance(me, dict) or "id" not in me:
            raise RuntimeError(f"Не удалось получить профиль: {me}")
        _user_id["value"] = me["id"]
    return _user_id["value"]


def _dump(x: Any) -> str:
    return json.dumps(x, ensure_ascii=False)


RO = ToolAnnotations(readOnlyHint=True, openWorldHint=True)


@mcp.tool(annotations=RO)
async def avito_whoami() -> str:
    """Профиль, к которому привязаны ключи API (id, имя, почта, телефон)."""
    return _dump(await _call("GET", "/core/v1/accounts/self"))


@mcp.tool(annotations=RO)
async def avito_balance() -> str:
    """Баланс кошелька и аванса профиля."""
    uid = await _uid()
    return _dump(await _call("GET", f"/core/v1/accounts/{uid}/balance/"))


@mcp.tool(annotations=RO)
async def avito_items(status: str = "active,old,removed,blocked,rejected", page: int = 1, per_page: int = 100) -> str:
    """Список объявлений. status — через запятую: active, old (истёкшие), removed (архив), blocked, rejected."""
    return _dump(await _call("GET", "/core/v1/items", {"status": status, "page": page, "per_page": per_page}))


@mcp.tool(annotations=RO)
async def avito_item(item_id: int) -> str:
    """Подробности одного объявления (статус, услуги продвижения, адрес)."""
    uid = await _uid()
    return _dump(await _call("GET", f"/core/v1/accounts/{uid}/items/{item_id}/"))


@mcp.tool(annotations=RO)
async def avito_items_stats(item_ids: list[int], date_from: str, date_to: str) -> str:
    """Статистика объявлений по дням (просмотры, контакты, избранное). Даты YYYY-MM-DD, период до 270 дней назад."""
    uid = await _uid()
    body = {
        "itemIds": item_ids,
        "dateFrom": date_from,
        "dateTo": date_to,
        "fields": ["uniqViews", "uniqContacts", "uniqFavorites"],
        "periodGrouping": "day",
    }
    return _dump(await _call("POST", f"/stats/v1/accounts/{uid}/items", body=body))


@mcp.tool(annotations=RO)
async def avito_chats(limit: int = 50, offset: int = 0, unread_only: bool = False) -> str:
    """Список чатов с клиентами."""
    uid = await _uid()
    q = {"limit": limit, "offset": offset, "unread_only": str(unread_only).lower()}
    return _dump(await _call("GET", f"/messenger/v2/accounts/{uid}/chats", q))


@mcp.tool(annotations=RO)
async def avito_chat_messages(chat_id: str, limit: int = 50) -> str:
    """Сообщения одного чата."""
    uid = await _uid()
    return _dump(await _call("GET", f"/messenger/v3/accounts/{uid}/chats/{chat_id}/messages/", {"limit": limit}))


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=True))
async def avito_request(method: str, path: str, query: dict | None = None, body: dict | list | None = None) -> str:
    """Любой метод API Авито (https://developers.avito.ru). path начинается с '/', например
    '/autoload/v1/profile'. В пути можно писать {user_id} — подставится id профиля.
    Методы, которые тратят деньги или пишут клиентам, — только после согласия владельца."""
    if not path.startswith("/"):
        path = "/" + path
    if "{user_id}" in path:
        path = path.replace("{user_id}", str(await _uid()))
    return _dump(await _call(method, path, query, body))


if __name__ == "__main__":
    import uvicorn
    from starlette.responses import PlainTextResponse
    from starlette.routing import Route

    app = mcp.streamable_http_app()
    app.router.routes.append(Route("/", lambda request: PlainTextResponse("ok")))
    uvicorn.run(app, host="0.0.0.0", port=PORT)
