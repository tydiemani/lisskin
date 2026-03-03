import asyncio
import aiohttp
from centrifuge import Client
# --- КОММЕНТАРИИ ПО СТРОКАМ ---

# 1. Мы импортируем необходимые инструменты:
#    asyncio — для управления временем и задачами (наш "официант").
#    aiohttp — для отправки HTTP-запросов (курьер за билетом).
#    Client из centrifuge — для работы с Websocket (постоянная труба данных).
import asyncio
import aiohttp
from centrifuge import Client

# 2. Мы записываем наш API-ключ. Это наш "паспорт" для входа в систему Lis-Skins.
api = 'b4c2fc1a-0b03-47c2-a13f-38ec78e87473'

# 3. Мы определяем адрес WebSocket-сервера. Это место, куда мы будем стучаться за скинами.
WS_URL = "wss://ws.lis-skins.com/connection/websocket"

# 4. Мы создаем асинхронную функцию для получения "билета" (токена) авторизации.
async def get_token():
    # 5. Адрес эндпоинта, где нам выдадут токен в обмен на API-ключ.
    url = 'https://api.lis-skins.com/v1/user/get-ws-token'
    
    # 6. Мы формируем заголовки. Это "конверт" для нашего запроса.
    #    Внутри мы кладем наш ключ в стандартном формате "Bearer <ключ>".
    headers = {"Authorization": f"Bearer {api}"}

    # 7. Мы открываем асинхронную сессию (невидимый браузер), 
    #    и гарантируем, что она закроется, даже если произойдет ошибка.
    async with aiohttp.ClientSession() as session:
        # 8. Мы отправляем GET-запрос с заголовками и ждем ответа от сервера.
        async with session.get(url, headers=headers) as resp:
            # 9. Мы читаем ответ сервера и превращаем его из текста в словарь Python (JSON).
            data = await resp.json()
            # 10. Мы вытаскиваем из словаря сам токен по ключу "token".
            token = data["data"]["token"]
            # 11. Мы возвращаем токен из функции, чтобы использовать его дальше.
            return token

# 12. Это главная асинхронная функция, где происходит вся работа.
async def main():
    # 13. Мы вызываем функцию получения токена и ждем, пока она вернет его нам.
    token = await get_token()
    
    # 14. Мы создаем клиента Centrifuge, передавая ему адрес сервера и токен авторизации.
    client = Client(WS_URL, token=token)

    # 15. Мы запускаем процесс подключения к WebSocket-серверу и ждем подтверждения.
    print("🔌 Подключаемся к WebSocket...")
    await client.connect()
    print("✅ WebSocket подключен!")
    
    # 16. Мы приостанавливаем работу основной функции на 5 секунд, 
    #     но клиент продолжает работать в фоне и держать связь.
    await asyncio.sleep(5)
    
    # 17. Мы отключаемся от сервера.
    await client.disconnect()
    print("🔌 Отключено.")

# 18. Это точка входа в программу. Если файл запущен напрямую, 
#     мы запускаем наш асинхронный "двигатель" (main).
if __name__ == "__main__":
    asyncio.run(main())