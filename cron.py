import requests
from bs4 import BeautifulSoup
import json

# === KONFIGURACJA ===
SEARCH_URL = "https://www.olx.pl/nieruchomosci/mieszkania/sprzedaz/katowice/?search%5Border%5D=created_at:desc&search%5Bfilter_float_price:from%5D=150000&search%5Bfilter_float_price:to%5D=450000&search%5Bfilter_float_m:from%5D=40&search%5Bfilter_enum_rooms%5D%5B0%5D=three"
SEEN_FILE = "seen_olx.json"
DISCORD_WEBHOOK = "https://discord.com/api/webhooks/1419308711213535485/WNkmj3GeF3ZbRrgviX7W9JRKHE5f9nb2BNWW6e_yR-SStD31tRCywH9Law57wyqgErhZ"

# === FUNKCJE ===
def load_seen():
    try:
        with open(SEEN_FILE) as f:
            return set(json.load(f))
    except FileNotFoundError:
        return set()

def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)

def fetch_offers():
    r = requests.get(SEARCH_URL, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(r.text, "html.parser")
    offers = []
    for ad in soup.select("div.css-1sw7q4x"):  # każdy kafelek ogłoszenia
        link_tag = ad.select_one("a")
        title_tag = ad.select_one("h6")
        price_tag = ad.select_one("p.css-13afqrm")
        if not link_tag or not title_tag or not price_tag:
            continue
        link = link_tag["href"]
        if link.startswith("/"):
            link = "https://www.olx.pl" + link
        offers.append({
            "title": title_tag.get_text(strip=True),
            "price": price_tag.get_text(strip=True),
            "link": link
        })
    return offers

def send_discord_message(offers):
    for offer in offers:
        data = {
            "content": f"🏠 **{offer['title']}**\n💰 {offer['price']}\n🔗 {offer['link']}"
        }
        requests.post(DISCORD_WEBHOOK, json=data)

def main():
    seen = load_seen()
    new_offers = []
    for offer in fetch_offers():
        if offer["link"] not in seen:
            new_offers.append(offer)
            seen.add(offer["link"])
    if new_offers:
        send_discord_message(new_offers)
    save_seen(seen)

if __name__ == "__main__":
    main()