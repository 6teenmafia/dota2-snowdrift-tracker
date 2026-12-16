import os
import requests

TG_TOKEN = os.environ["TG_TOKEN"]
TG_CHAT_ID = os.environ["TG_CHAT_ID"]
MAX_PRICE_RUB = 1500.0  # Ваш потолок цены в рублях

# Собираем адреса по частям, чтобы ссылки не обрезались
TG_API = "https://api." + "telegram.org/bot" + TG_TOKEN + "/sendMessage"
MARKET_API = "https://market." + "dota2.net/api/v2/prices/RUB.json"
STEAM_API = "https://steamcommunity." + "com/market/listings/570/Unusual%20Claws%20of%20the%20Grey%20Ghost/render/"

def send_telegram(text):
    r = requests.post(TG_API, json={"chat_id": TG_CHAT_ID, "text": text, "disable_web_page_preview": True})
    print("Telegram status:", r.status_code, r.text)

def check_market_dota2():
    try:
        resp = requests.get(MARKET_API, timeout=15).json()
        if not resp.get("success"):
            return
        for item in resp.get("items", []):
            name = item.get("market_hash_name", "")
            price = float(item.get("price", 999999))
            if "Unusual Claws of the Grey Ghost" in name and price <= MAX_PRICE_RUB:
                send_telegram(
                    f"🔥 Найден лот на Market.Dota2.net!\n"
                    f"Предмет: {name}\n"
                    f"Цена: {price} ₽ (проверьте самоцвет Snowdrift в карточке)\n"
                    f"Ссылка: https://dota2.net"
                )
                break
    except Exception as e:
        print(f"Market error: {e}")

def check_steam_snowdrift():
    params = {
        "query": "Snowdrift",
        "start": 0,
        "count": 10,
        "currency": 5,
        "language": "russian",
        "filter": "Snowdrift"
    }
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = requests.get(STEAM_API, params=params, headers=headers, timeout=15).json()
        listinginfo = resp.get("listinginfo", {})
        if not listinginfo:
            print("Steam: лотов со Snowdrift не найдено или лимит запросов")
            return
        prices = []
        for lot in listinginfo.values():
            if "converted_price" in lot and "converted_fee" in lot:
                total_rub = (lot["converted_price"] + lot["converted_fee"]) / 100.0
                prices.append(total_rub)
        if prices:
            min_price = min(prices)
            print(f"Минимальная цена в Steam (Snowdrift): {min_price:.2f} ₽")
            if min_price <= MAX_PRICE_RUB:
                send_telegram(
                    f"❄️ Найден лот со Snowdrift в Steam!\n"
                    f"Минимальная цена: {min_price:.2f} ₽\n"
                    f"Ссылка: https://steamcommunity.com"
                )
    except Exception as e:
        print(f"Steam error: {e}")

if __name__ == "__main__":
    # Тестовое сообщение при ручном запуске (потом эту строку можно удалить)
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        send_telegram("✅ Трекер Snowdrift успешно подключен и работает!")
    check_market_dota2()
    check_steam_snowdrift()
