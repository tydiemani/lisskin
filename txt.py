#    Client из centrifuge — для работы с Websocket (постоянная труба данных).
import asyncio
import aiohttp
from centrifuge import Client, SubscriptionEventHandler, PublicationContext

# 2. Мы записываем наш API-ключ. Это наш "паспорт" для входа в систему Lis-Skins.
api = 'b4c2fc1a-0b03-47c2-a13f-38ec78e87473'

# 3. Мы определяем адрес WebSocket-сервера. Это место, куда мы будем стучаться за скинами.
WS_URL = "wss://ws.lis-skins.com/connection/websocket"

1232

class MarketHandler(SubscriptionEventHandler):
    async def on_publication(self, ctx: PublicationContext):
        
        # Попробуем достать данные из .pub
        if ctx.pub and ctx.pub.data:
            skin_data = ctx.pub.data
            print(skin_data.get('name'), skin_data.get('price'))
        
async def get_token():
    url = 'https://api.lis-skins.com/v1/user/get-ws-token'
    headers = {"Authorization": f"Bearer {api}"}
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            data = await resp.json()
            return data['data']['token']
        

async def main():
    token = await get_token()
    print('Token id done!!')

    client = Client(WS_URL, token=token)

    print("🔌 Подключаемся к WebSocket...")
    await client.connect()
    print("✅ WebSocket подключен!")

    sub = client.new_subscription("public:obtained-skins")
    sub.events = MarketHandler()
    await sub.subscribe()
    print("📢 Подписка на канал скинов оформлена!")

    await asyncio.Future()

if __name__ == '__main__':
    asyncio.run(main())