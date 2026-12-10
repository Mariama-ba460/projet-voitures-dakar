# Dakar Cars Data App

## Fichiers
- `app.py` : application Streamlit
- `scraper.py` : scraping Selenium + nettoyage
- `database.py` : base SQLite `data/cars.db` (tables `dakar_auto` et `gaaraas`)
- `webscraper/` : sitemaps à importer dans l'extension Web Scraper
- `data/raw/` : CSV bruts de Web Scraper

## Étapes
1. `pip install -r requirements.txt` (Google Chrome doit être installé)
2. `python scraper.py` : remplit la base (long)
3. Web Scraper : F12 > Web Scraper > Create new sitemap > Import sitemap, coller le JSON, Scrape, exporter en CSV vers `data/raw/`.
   Dans l'URL `[1-100]`, mettre pour Dakar-Auto le numéro réel de la dernière page.
4. Créer les formulaires Kobo et Google, puis coller leurs liens en haut de `app.py`
5. `streamlit run app.py`
6. Pousser tout sur GitHub (avec `data/cars.db` et les CSV), puis déployer sur share.streamlit.io

Sur Streamlit Cloud, les données ajoutées en ligne sont perdues au redémarrage :
la base de référence est celle présente sur GitHub.
