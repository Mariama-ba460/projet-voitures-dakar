"""Scraping avec Selenium (repris du notebook) puis nettoyage."""
import shutil

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

from database import save

URLS = {
    "dakar_auto": "https://dakar-auto.com/senegal/voitures-4?&page={}",
    "gaaraas": "https://www.gaaraas.com/fr/users/dakar-auto?page={}",
}
CARDS = {"dakar_auto": "div.listing-card", "gaaraas": "a.common-ad-card"}


def get_driver():
    """Chrome sans fenêtre (fonctionne en local et sur Streamlit Cloud)."""
    options = webdriver.ChromeOptions()
    for arg in ["--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
                "--window-size=1920,1080"]:
        options.add_argument(arg)
    service = None
    if shutil.which("chromium") and shutil.which("chromedriver"):  # serveur Linux
        options.binary_location = shutil.which("chromium")
        service = Service(shutil.which("chromedriver"))
    driver = webdriver.Chrome(options=options, service=service)
    driver.implicitly_wait(3)
    return driver


def css(card, selector):
    return card.find_element(By.CSS_SELECTOR, selector)


def parse_dakar_auto(card):
    title = css(card, "h2 a").get_attribute("title").split()
    header = css(card, "div.listing-card__header__content").text.split()
    details = css(card, "div.listing-card__details.mb-2").text.split()
    return {
        "brand": title[0],
        "model": " ".join(title[1:-1]),
        "year": title[-1],
        "condition": header[3],
        "price": "".join(header[7:]),
        "mileage": "".join(details[4:6]),
        "transmission": details[-2],
        "fuel": details[-1],
        "owner": css(card, "p.time-author.m-0").text.replace("Par ", "", 1).strip(),
        "image_url": css(card, "img").get_attribute("src"),
        "category": " ".join(header[0:3]),
    }


def parse_gaaraas(card):
    title = css(card, "h4").get_attribute("title").split()  # année marque modèle

    def text(selector):  # textContent lit aussi le texte masqué
        return css(card, selector).get_attribute("textContent").strip()

    return {
        "brand": title[1],
        "model": " ".join(title[2:]),
        "year": title[0],
        "price": text("span.price-wrap"),
        "mileage": text("div.ad-vehicle-mileage"),
        "gearbox": text("div.transmission"),
        "region": text("div.location"),
    }


PARSERS = {"dakar_auto": parse_dakar_auto, "gaaraas": parse_gaaraas}


def clean(df):
    """Convertit les nombres, retire les doublons et les lignes sans marque."""
    if df.empty:
        return df
    df = df.copy()
    for col in ["price", "mileage", "year"]:
        digits = df[col].astype(str).str.replace(r"\.0$", "", regex=True)
        digits = digits.str.replace(r"\D", "", regex=True)  # garde les chiffres
        df[col] = pd.to_numeric(digits, errors="coerce")
    return df.dropna(subset=["brand"]).drop_duplicates()


def scrape(source, first_page, last_page=None, progress=None):
    """Scrape de first_page à last_page. last_page=None : jusqu'à la dernière page."""
    driver = get_driver()
    rows, errors, previous = [], 0, None
    page = first_page
    try:
        while last_page is None or page <= last_page:
            driver.get(URLS[source].format(page))
            cards = driver.find_elements(By.CSS_SELECTOR, CARDS[source])
            data = []
            for card in cards:
                try:
                    data.append(PARSERS[source](card))
                except Exception:
                    errors += 1  # annonce incomplète
            # Arrêt si la page est vide ou répète la précédente (fin de la liste)
            if not cards or data == previous:
                break
            rows += data
            previous = data
            print(f"{source} page {page}: {len(data)} annonces ({errors} ignorées au total)")
            if progress and last_page:
                progress((page - first_page + 1) / (last_page - first_page + 1))
            page += 1
    finally:
        driver.quit()
    return clean(pd.DataFrame(rows))


if __name__ == "__main__":
    # Collecte complète : toutes les pages de Dakar-Auto, 100 pages de Gaaraas
    for source, last in [("dakar_auto", None), ("gaaraas", 100)]:
        df = scrape(source, 1, last)
        total = save(source, df)
        print(f"{source}: {total} lignes dans la base")
