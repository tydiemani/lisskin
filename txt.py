import asyncio
import aiohttp
from centrifuge import Client, SubscriptionEventHandler, PublicationContext
from dataclasses import dataclass, asdict
from typing import List

@dataclass
class SkinData:
    id: int
    name: str
    price: float
    

api = "89993d6a-34e9-4987-aca3-3759e3e71e55"
WS_URL = "wss://ws.lis-skins.com/connection/websocket"




import json
import aiofiles
from centrifuge import SubscriptionEventHandler, PublicationContext

class MarketHandler(SubscriptionEventHandler):
    def __init__(self, filename: str = "skins_data.json"):
        self.filename = filename

    async def _load_skins(self):
        try:
            async with aiofiles.open(self.filename, 'r', encoding='utf-8') as f:
                content = await f.read()
                data = json.loads(content)
            return [SkinData(**item) for item in data]
        except FileNotFoundError:
            return []
        except Exception as e:
            print(f"⚠️ Ошибка загрузки: {e}")
            return []

    async def _save_skins(self, skins):
        try:
            content = json.dumps([asdict(s) for s in skins], ensure_ascii=False, indent=2)
            async with aiofiles.open(self.filename, 'w', encoding='utf-8') as f:
                await f.write(content)
        except Exception as e:
            print(f"⚠️ Ошибка сохранения: {e}")

    async def on_publication(self, ctx: PublicationContext):
        if not ctx.pub or not ctx.pub.data:
            return

        data = ctx.pub.data

    # Игнорируем пустые сообщения
        if data == {}:
            return

    # Проверяем game_id — нас интересует только игра с id = 1 (CS:GO/CS2)
        if data.get("game_id") != 1:
            return  # пропускаем все остальные игры

    # Выводим все события для отладки (можно закомментировать потом)
        print("📦 Событие:", data.get("event"), "| Данные:", data)

    # Фильтруем только нужное событие изменения цены
        if data.get("event") != "obtained_skin_price_changed":
            return  # не наше событие

    # Извлекаем поля
        skin_id = data.get("id")
        name = data.get("name")
        price = data.get("price")

        if skin_id is None or name is None or price is None:
            print("⚠️ Неполные данные в событии:", data)
            return

    # Загружаем текущие скины из файла
        skins = await self._load_skins()

    # Поиск по id
        found = False
        for skin in skins:
            if skin.id == skin_id:
            # Проверяем, изменилась ли цена (с учётом точности float)
                if abs(skin.price - price) > 0.001:
                    skin.price = price
                    print(f"🔄 Цена обновлена: {skin.name} -> {price:.2f}")
                if skin.name != name:
                    skin.name = name
                found = True
                break

        if not found:
        # Добавляем новый скин
            new_skin = SkinData(id=skin_id, name=name, price=price)
            skins.append(new_skin)
            print(f"➕ Добавлен новый скин: {name} (id: {skin_id})")

    # Сохраняем обновлённый список
        await self._save_skins(skins)



async def get_token():
    url = "https://api.lis-skins.com/v1/user/get-ws-token"
    headers = {"Authorization": f"Bearer {api}"}
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            data = await resp.json()
            return data["data"]["token"]


async def main():
    token = await get_token()
    print("Token id done!!")

    client = Client(WS_URL, token=token)

    print("🔌 Подключаемся к WebSocket...")
    await client.connect()
    print("✅ WebSocket подключен!")

    sub = client.new_subscription("public:obtained-skins")
    sub.events = MarketHandler()
    await sub.subscribe()
    print("📢 Подписка на канал скинов оформлена!")

    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
