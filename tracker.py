import os
import json
import requests

TG_TOKEN = os.environ["TG_TOKEN"]
TG_CHAT_ID = os.environ["TG_CHAT_ID"]
MAX_PRICE_RUB = 2000.0
STATE_FILE = "last_price.json"

TG_API = "https://api." + "telegram.org/bot" + TG_TOKEN + "/sendMessage"
MARKET_API = "https://market." + "dota2.net/api/v2/prices/RUB.json"
STEAM_API = "https://steamcommunity." + "com/market/listings/570/Unusual%20Claws%20of%20the%20Grey%20Ghost/render/"

# Прямые ссылки на конкретные карточки товара
MARKET_URL = "https://market." + "dota2.net/item/5651562745-8705367424-Unusual%20Claws%20of%20the%20Grey%20Ghost/"
STEAM_URL = "https://steamcommunity." + "com/market/listings/570/Unusual%20Claws%20of%20the%20Grey%20Ghost?filter=Snowdrift"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"market": None, "steam": None}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f)

def send_telegram(text):
    requests.post(TG_API, json={"chat_id": TG_CHAT_ID, "text": text, "disable_web_page_preview": True})

def check_market_dota2(state):
    try:
        resp = requests.get(MARKET_API, timeout=15).json()
        if not resp.get("success"):
            return
        for item in resp.get("items", []):
            name = item.get("market_hash_name", "")
            price = float(item.get("price", 999999))
            if "Unusual Claws of the Grey Ghost" in name and price <= MAX_PRICE_RUB:
                if state["market"] != price:
                    send_telegram(
                        f"🔥 Найден лот на Market.Dota2.net!\n"
                        f"Цена: {price} ₽ (проверьте самоцвет Snowdrift)\n"
                        f"Открыть карточку:\n{MARKET_URL}"
                    )
                    state["market"] = price
                break
    except Exception as e:
        print(f"Market error: {e}")

def check_steam_snowdrift(state):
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
            return
        prices = []
        for lot in listinginfo.values():
            if "converted_price" in lot and "converted_fee" in lot:
                total_rub = (lot["converted_price"] + lot["converted_fee"]) / 100.0
                prices.append(total_rub)
        if prices:
            min_price = round(min(prices), 2)
            if min_price <= MAX_PRICE_RUB and state["steam"] != min_price:
                send_telegram(
                    f"❄️ Найден лот со Snowdrift в Steam!\n"
                    f"Минимальная цена: {min_price:.2f} ₽\n"
                    f"Открыть лоты со Snowdrift:\n{STEAM_URL}"
                )
                state["steam"] = min_price
    except Exception as e:
        print(f"Steam error: {e}")

if __name__ == "__main__":
    state = load_state()
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        send_telegram(f"✅ Прямые ссылки подключены!\nMarket: {MARKET_URL}\nSteam: {STEAM_URL}")
    check_market_dota2(state)
    check_steam_snowdrift(state)
    save_state(state)
