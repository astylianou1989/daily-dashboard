import streamlit as st
import urllib.request
import xml.etree.ElementTree as ET
import json
import yfinance as yf  # <-- Our new library!

# 1. Setup the Web Page
st.set_page_config(page_title="My Daily Briefing", page_icon="☕", layout="centered")
st.title("Good Morning. Here is your briefing.")
st.markdown("Check this once. Then close the tab.")
st.divider() 

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}


# --- NEW SECTION: MARKET OVERVIEW ---
st.header("📈 Market Overview")
try:
    # You can change these to whatever you hold in Lightyear!
    # "VUSA.L" is Vanguard S&P 500 on the London Stock Exchange. "WISE.L" is Wise.
    tickers = {"Vanguard S&P 500": "VUSA.L", "Wise Plc": "WISE.L"}
    
    # Create side-by-side columns
    cols = st.columns(len(tickers))
    
    # Loop through the stocks and pull the data
    for i, (name, symbol) in enumerate(tickers.items()):
        ticker_data = yf.Ticker(symbol)
        # Pull the last 2 days of data so we can calculate the daily change
        hist = ticker_data.history(period="2d")
        
        if len(hist) >= 2:
            prev_close = hist['Close'].iloc[0]
            current = hist['Close'].iloc[1]
            change = current - prev_close
            pct_change = (change / prev_close) * 100
            
            # Streamlit's metric card handles the green/red arrows automatically!
            cols[i].metric(
                label=name, 
                value=f"£{current:.2f}", 
                delta=f"{change:.2f} ({pct_change:.2f}%)"
            )
        else:
            cols[i].metric(label=name, value="Market Closed/Error")
            
except Exception as e:
    st.error(f"Could not load market data right now.")

st.divider()


# --- SECTION 1: LIVE FX RATES ---
st.header("💱 Live FX Rates")
try:
    fx_url = "https://api.frankfurter.app/latest?from=GBP&to=USD,EUR"
    req_fx = urllib.request.Request(fx_url, headers=headers)
    fx_data = json.loads(urllib.request.urlopen(req_fx).read())

    usd = fx_data['rates']['USD']
    eur = fx_data['rates']['EUR']

    col1, col2 = st.columns(2)
    col1.metric(label="GBP to USD", value=f"${usd}")
    col2.metric(label="GBP to EUR", value=f"€{eur}")

except Exception as e:
    st.error("Could not load FX rates right now.")

st.divider()


# --- SECTION 2: FINANCIAL TIMES ---
st.header("📰 The Financial Times (Top 3)")
try:
    ft_url = "https://www.ft.com/?format=rss"
    req_ft = urllib.request.Request(ft_url, headers=headers)
    xml_tree = ET.fromstring(urllib.request.urlopen(req_ft).read())

    count = 0
    for item in xml_tree.iter('item'):
        title = item.find('title').text
        link = item.find('link').text
        st.markdown(f"- [{title}]({link})") 
        count += 1
        if count == 3: 
            break

except Exception as e:
    st.error("Could not load the FT right now.")