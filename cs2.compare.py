from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import re
import urllib.parse
import httpx
import cloudscraper
import pandas as pd

# Tradeit fiyatlarını çekmek için:
def parse_price(price_text):
    price_text = price_text.replace("₺", "").strip()
    if '-' in price_text:
        price_text = price_text.split('-')[0].strip()
    price_text = price_text.replace('.', ',').replace(',', '.')
    try:
        return float(price_text)
    except:
        return None

def get_tradeit_data():
    options = Options()
    # options.add_argument("--headless")  # İstersen headless yapabilirsin
    options.add_argument("--disable-gpu")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    driver = webdriver.Chrome(options=options)
    driver.get("https://tradeit.gg/csgo/store")

    print("Tradeit sayfası açıldı, 15 sn bekle manuel scroll için...")
    time.sleep(30)  # Manuel scroll yap

    items = driver.find_elements(By.CSS_SELECTOR, "div.item-cell.item")
    print(f"Tradeit ürün sayısı: {len(items)}")

    results = {}
    for item in items:
        try:
            img = item.find_element(By.TAG_NAME, "img")
            img_src = img.get_attribute("src")
            decoded_url = urllib.parse.unquote(img_src)

            match = re.search(r"csgo/(.+?)_140x140\.webp", decoded_url)
            full_name = match.group(1).replace("%20", " ") if match else ""

            price_el = item.find_element(By.CSS_SELECTOR, ".price")
            price_text = price_el.text if price_el else ""
            price = parse_price(price_text)

            if full_name and price is not None:
                results[full_name] = price
        except Exception as e:
            print(f"Tradeit ürün okuma hatası: {e}")
            continue

    driver.quit()
    return results


# ByNoGame fiyatlarını çekmek için:
def get_bynogame_prices(limit=500, sayfa_sayisi=10):
    all_items = {}
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }
    scraper = cloudscraper.create_scraper()
    for page in range(1, sayfa_sayisi + 1):
        url = f"https://gw.bynogame.com/steam-listings/v2/listings?limit={limit}&page={page}&sort=Id:-1"
        try:
            r = scraper.get(url, headers=headers, timeout=15)
            r.raise_for_status()
            json_data = r.json()
            items = json_data.get("data", {}).get("result", [])
            for item in items:
                product_info = item.get("product", {})
                name = product_info.get("marketHashName")
                price = item.get("price")
                if name and isinstance(price, (int, float)):
                    all_items[name] = price
            print(f"ByNoGame Sayfa {page} verisi alındı, ürün sayısı: {len(items)}")
        except Exception as e:
            print(f"ByNoGame sayfa {page} alınamadı: {e}")
    return all_items

def compare_and_save_to_excel(tradeit_data, bynogame_data, min_kar_orani=-1000, filename="kar_analizi.xlsx"):
    result_list = []

    for skin, alis_fiyat in bynogame_data.items():
        satis_fiyat = tradeit_data.get(skin)
        if satis_fiyat is None:
            continue  # Tradeit fiyatı yoksa atla

        kar = satis_fiyat - alis_fiyat
        if alis_fiyat == 0:
            continue
        kar_orani = kar / alis_fiyat

        if kar_orani >= min_kar_orani:
            result_list.append({
                "Skin": skin,
                "ByNoGame Alış Fiyatı": alis_fiyat,
                "Tradeit Satış Fiyatı": satis_fiyat,
                "Kar": kar,
                "Kar Oranı (%)": round(kar_orani * 100, 2)
            })

    if not result_list:
        print("Kar eden ürün bulunamadı.")
        df = pd.DataFrame(columns=["Skin", "ByNoGame Alış Fiyatı", "Tradeit Satış Fiyatı", "Kar", "Kar Oranı (%)"])
    else:
        df = pd.DataFrame(result_list).sort_values(by="Kar", ascending=False)

    df.to_excel(filename, index=False)
    print(f"Excel dosyası '{filename}' olarak kaydedildi, toplam {len(df)} ürün.")


def main():
    print("Tradeit verisi çekiliyor...")
    tradeit_data = get_tradeit_data()
    print("ByNoGame verisi çekiliyor...")
    bynogame_data = get_bynogame_prices()

    print("Veriler karşılaştırılıyor ve Excel dosyasına yazılıyor...")
    compare_and_save_to_excel(tradeit_data, bynogame_data, min_kar_orani=-1000)

if __name__ == "__main__":
    main()

