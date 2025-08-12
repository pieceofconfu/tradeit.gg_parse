from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import re
import urllib.parse
import pandas as pd

def parse_price(price_text):
    # ₺ sembolünü kaldırıyoruz
    price_text = price_text.replace("₺", "")
    
    # - işaretinden sonrasını temizliyoruz
    if '-' in price_text:
        price_text = price_text.split('-')[0]

    # Nokta ve virgülün yerini değiştiriyoruz
    price_text = price_text.replace('.', 'TEMP').replace(',', '.').replace('TEMP', ',')

    return price_text

def get_tradeit_data():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    driver = webdriver.Chrome(options=options)
    driver.get("https://tradeit.gg/csgo/store")

    print("Tradeit.gg sayfası açıldı. Lütfen manuel scroll yap (15 saniye)...")
    time.sleep(15)  # Manuel scroll

    items = driver.find_elements(By.CSS_SELECTOR, "div.item-cell.item")
    print(f"Toplam ürün sayısı: {len(items)}")

    results = []
    for item in items:
        try:
            img = item.find_element(By.TAG_NAME, "img")
            img_src = img.get_attribute("src")
            decoded_url = urllib.parse.unquote(img_src)

            # src'den formatlı ismi çek
            match = re.search(r"csgo/(.+?)_140x140\.webp", decoded_url)
            full_name = match.group(1) if match else ""
            full_name = full_name.replace("%20", " ")

            price_el = item.find_element(By.CSS_SELECTOR, ".price")
            price_text = price_el.text if price_el else ""
            price = parse_price(price_text)

            if full_name and price is not None:
                results.append({
                    "skin": full_name,
                    "price": price,
                    "raw_price": price_text
                })
        except Exception as e:
            print(f"Ürün okuma hatası: {e}")
            continue

    driver.quit()
    return results

def save_to_excel(data, filename="tradeit_prices.xlsx"):
    df = pd.DataFrame(data)
    df.to_excel(filename, index=False)
    print(f"Veriler '{filename}' dosyasına kaydedildi.")

def main():
    data = get_tradeit_data()
    save_to_excel(data)

if __name__ == "__main__":
    main()
