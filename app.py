from pathlib import Path

import streamlit as st

from database import load, save
from scraper import scrape

# ===== À REMPLACER par les liens de tes formulaires =====
KOBO_URL = "https://ee.kobotoolbox.org/x/ZydA93G4"
GOOGLE_URL = "https://docs.google.com/forms/d/e/1FAIpQLScaCIHyjDCM2Wcku0mAOLhwNmJm2M0_zGx-zl5j21BkIRwoFQ/viewform?usp=dialog"

SOURCES = {"Dakar-Auto": "dakar_auto", "Gaaraas": "gaaraas"}

st.set_page_config(page_title="Dakar Cars Data App", layout="wide")
st.markdown("""
<style>
.stApp {background: radial-gradient(circle, #12849a, #064e63); color: white;}
header[data-testid="stHeader"] {background: transparent;}
section[data-testid="stSidebar"] {background: #6fb1e8;}
h1 {text-align: center;}
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp li, .stApp label {color: white;}
.stButton button, .stDownloadButton button, .stLinkButton a {background: #8d949e; border: none;}
div[data-testid="stAlert"] p {color: #0b3d2e !important;}
</style>
""", unsafe_allow_html=True)

st.title("DAKAR CARS DATA APP")
st.markdown("""
This app scrapes car listings with **Selenium**, lets you download the raw data
and explore the cleaned data.

* **Python libraries:** streamlit, pandas, selenium, sqlite3
* **Data sources:** [Dakar-Auto](https://dakar-auto.com/senegal/voitures-4) and
  [Gaaraas](https://www.gaaraas.com/fr/users/dakar-auto)
""")

st.sidebar.header("User Input Features")
pages = st.sidebar.selectbox("Pages indexes", list(range(1, 101)), index=1)
option = st.sidebar.selectbox("Options", [
    "Scrape data using Selenium",
    "Download scraped data",
    "Dashboard of the data",
    "Evaluate the App",
])

if option == "Scrape data using Selenium":
    for name, table in SOURCES.items():
        if st.button(f"{name} data", use_container_width=True):
            bar = st.progress(0.0)
            try:
                with st.spinner("Scraping..."):
                    df = scrape(table, 1, pages, bar.progress)
                if df.empty:
                    st.warning("No data found. The website may be blocking or has changed.")
                else:
                    total = save(table, df)
                    st.success(f"{len(df)} rows scraped. {total} rows in the database.")
                    st.dataframe(df)
            except Exception as error:
                st.error(f"Scraping failed: {error}")

elif option == "Download scraped data":
    st.subheader("Raw data (Web Scraper, not cleaned)")
    files = sorted(Path("data/raw").glob("*.csv"))
    if not files:
        st.info("Add the Web Scraper CSV files to the data/raw folder.")
    for file in files:
        st.download_button(f"Download {file.name}", file.read_bytes(), file.name,
                           "text/csv", use_container_width=True)

elif option == "Dashboard of the data":
    name = st.radio("Source", list(SOURCES), horizontal=True)
    df = load(SOURCES[name])
    if df.empty:
        st.info("No data yet. Run `python scraper.py` or use the scraping option.")
    else:
        brands = st.multiselect("Brand", sorted(df["brand"].unique()))
        if brands:
            df = df[df["brand"].isin(brands)]

        col1, col2, col3 = st.columns(3)
        col1.metric("Listings", len(df))
        col2.metric("Median price (FCFA)", f"{df['price'].median():,.0f}")
        col3.metric("Median mileage (km)", f"{df['mileage'].median():,.0f}")

        gearbox = "transmission" if "transmission" in df else "gearbox"
        place = "fuel" if "fuel" in df else "region"
        left, right = st.columns(2)
        left.subheader("Top 10 brands")
        left.bar_chart(df["brand"].value_counts().head(10))
        right.subheader("Listings per year")
        right.bar_chart(df["year"].dropna().astype(int).value_counts().sort_index())
        left.subheader("Gearbox")
        left.bar_chart(df[gearbox].value_counts())
        right.subheader(place.capitalize())
        right.bar_chart(df[place].value_counts().head(10))
        st.dataframe(df)

else:
    st.subheader("Give us your feedback")
    col1, col2 = st.columns(2)
    col1.link_button("Kobo evaluation form", KOBO_URL, use_container_width=True)
    col2.link_button("Google evaluation form", GOOGLE_URL, use_container_width=True)
