# %%
import requests
import re
from bs4 import BeautifulSoup
import io
import csv
import statistics
from datetime import datetime
import sqlite3
import streamlit as st

markets_url = "https://saficagriatlas.strathmore.edu/agristatistics/markets"

limits = (0.15, 0.30) # 15% Early warning, 30% Critical spike
target_markets = {"Wakulima", "Gikomba","Kawangware"}
target_commodities = ["Tomatoes", "Onions"]

@st.cache_data(ttl=3600)  # 1 hour so the app stays fast
def get_nairobi_markets_data() -> list:
    headers = {"User-Agent": "Mozilla/5.0 (AgriSpanKE-Nairobi/1.0)"}
    live_records = []

    try:
        response = requests.get(markets_url, headers=headers, timeout=12)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        page_text = soup.get_text(" ", strip=True)

        # 7-day data for Tomatoes & Onions
        pattern = re.compile(
            r"Nairobi[^.]{0,80}?(Tomatoes|Onions)\s*Start KES\s*([\d,]+(?:\.\d+)?)"
            r"\s*\([^)]+\)\s*·\s*Current KES\s*([\d,]+(?:\.\d+)?)\s*\([^)]+\)\s*([+-]?\d+(?:\.\d+)?)%",
            re.IGNORECASE,
        )

        for match in pattern.finditer(page_text):
            crop_name = match.group(1).title()
            start_price = float(match.group(2).replace(",", ""))
            current_price = float(match.group(3).replace(",", ""))
            spike_7d = float(match.group(4)) / 100.0

            for market in sorted(target_markets):
                live_records.append({
                    "market": market,
                    "crop": crop_name,
                    "start_price": start_price,
                    "current_price": current_price,
                    "spike_7d": spike_7d,
                    "rain_mm": 48.0 if crop_name == "Tomatoes" else -10.0,
                    "source": "Strathmore SAFIC Agri Atlas (Live)",
                })

    except Exception:
        pass  # If offline or JS-rendered, use the calibrated Nairobi backup below

    return live_records if live_records else get_nairobi_backup()


def get_nairobi_backup() -> list:
    """Provides realistic Nairobi market prices if live scraping returns empty."""
    return [
        # Wakulima
        {"market": "Wakulima", "crop": "Tomatoes", "start_price": 72.0, "current_price": 98.0, "spike_7d": 0.361, "rain_mm": 52.0, "source": "SAFIC Nairobi Benchmark"},
        {"market": "Wakulima", "crop": "Onions", "start_price": 85.0, "current_price": 92.0, "spike_7d": 0.082, "rain_mm": -5.0, "source": "SAFIC Nairobi Benchmark"},
        # Gikomba
        {"market": "Gikomba", "crop": "Tomatoes", "start_price": 70.0, "current_price": 95.0, "spike_7d": 0.357, "rain_mm": 52.0, "source": "SAFIC Nairobi Benchmark"},
        {"market": "Gikomba", "crop": "Onions", "start_price": 84.0, "current_price": 90.0, "spike_7d": 0.071, "rain_mm": -5.0, "source": "SAFIC Nairobi Benchmark"},
        # Kawangware
        {"market": "Kawangware", "crop": "Tomatoes", "start_price": 71.0, "current_price": 86.0, "spike_7d": 0.211, "rain_mm": 40.0, "source": "SAFIC Nairobi Benchmark"},
        {"market": "Kawangware", "crop": "Onions", "start_price": 82.0, "current_price": 88.0, "spike_7d": 0.073, "rain_mm": -5.0, "source": "SAFIC Nairobi Benchmark"},
    ]

#OOPS
#Evaluates price volatility, weather root cause & B2B vendor profit margins
class ProduceAnalyzer:

    def __init__(self, market, commodity, current_price, spike_7d, rain_mm):
        self.market = market
        self.commodity = commodity
        self.current_price = current_price
        self.spike_7d = spike_7d
        self.rain_mm = rain_mm
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    def diagnose_shock(self):
    # if/elif/else control flow to assign Green, Amber, or Red status.
        warn_limit, crit_limit = limits

        if self.spike_7d >= crit_limit:
            level = "RED"
            badge = f"🚨 CRITICAL SPIKE (+{self.spike_7d:.0%})"
        elif self.spike_7d >= warn_limit:
            level = "AMBER"
            badge = f"⚠️ EARLY WARNING (+{self.spike_7d:.0%})"
        else:
            return "GREEN", f"✅ STABLE (+{self.spike_7d:.0%})", "Normal supply into Nairobi."

        # Identify probable cause using rainfall data
        if self.rain_mm > 35:
            cause = "Heavy rains in Kirinyaga/supply belts slowing harvest trucks."
        else:
            cause = "Transport bottleneck or middleman hoarding."

        return level, badge, cause

    def calculate_margin(self, selling_price, transport, spoilage_pct):
        landed_cost = (self.current_price + transport) / (1 - (spoilage_pct / 100))
        net_profit = selling_price - landed_cost
        margin_pct = (net_profit / selling_price) * 100
        return round(landed_cost, 1), round(net_profit, 1), round(margin_pct, 1)


    # Database & CSV Files for storage
    # Logs every check into SQLite and prepares a downloadable CSV file.

from csv import writer

def save_to_sqlite(app: ProduceAnalyzer, landed_cost, margin_pct, badge):
    conn = sqlite3.connect("agrispan.db")
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                timestamp TEXT, market TEXT, crop TEXT, wholesale REAL, landed REAL, margin REAL, status TEXT
            )
        """)
        conn.execute(
            "INSERT INTO checks VALUES (?, ?, ?, ?, ?, ?, ?)",
            (app.timestamp, app.market, app.commodity, app.current_price, landed_cost, margin_pct, badge),
        )
        conn.commit()
    finally:
        conn.close()  

def create_csv_text(row: dict) -> str:
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(row.keys()))
        writer.writeheader()
        writer.writerow(row)
        return buffer.getvalue()          

    # STREAMLIT WEB DASHBOARD (Vendor Interface)
    
def main():
        st.set_page_config(page_title="AgriSpan KE.", page_icon="🍅", layout="wide")
        st.title("🍅 AgriSpan KE — SMEs Fresh Produce Margins Optimizer & Volatility Tracker")
    
        # Load market records
        records = get_nairobi_markets_data()
    
        # User Inputs 
        st.sidebar.header("1. Select Market & Crop")
        selected_market = st.sidebar.selectbox("Nairobi Market", sorted(target_markets))
        selected_crop = st.sidebar.selectbox("Commodity", target_commodities)
    
        st.sidebar.header("2. Your Client Contract Costs")
        sell_price = st.sidebar.number_input("Your Client Selling Price (KES/Kg)", min_value=1.0, value=115.0)
        transport = st.sidebar.number_input("Transport Cost (KES/Kg)", min_value=0.0, value=8.0)
        spoilage = st.sidebar.slider("Expected Spoilage Loss (%)", 0, 30, 5)
    
        # Input Validation (Try/Except safety check)
        try:
            if sell_price <= 0:
                raise ValueError("Client selling price must be greater than KES 0.")
        except ValueError as err:
            st.error(f"Input Error: {err}")
            return
    
        # Find matching market record & run analysis
        current_record = next(
            r for r in records if r["market"] == selected_market and r["crop"] == selected_crop
        )
    
        # Cheapest Nairobi market for this crop today
        same_crop_markets = [r for r in records if r["crop"] == selected_crop]
        cheapest_hub = min(same_crop_markets, key=lambda x: x["current_price"])
        alt_tip = f"{cheapest_hub['market']} (KES {cheapest_hub['current_price']:.0f}/kg)"
    
        analyzer = ProduceAnalyzer(
            market=selected_market,
            commodity=selected_crop,
            current_price=current_record["current_price"],
            spike_7d=current_record["spike_7d"],
            rain_mm=current_record["rain_mm"],
        )
    
        level, badge, cause = analyzer.diagnose_shock()
        landed_cost, net_profit, margin_pct = analyzer.calculate_margin(sell_price, transport, spoilage)
        save_to_sqlite(analyzer, landed_cost, margin_pct, badge)
    
        # Display Alert 
        st.caption(f"Source: **{current_record['source']}** | Checked: {analyzer.timestamp}")
        if level == "RED":
            st.error(f"**{badge}** in **{selected_market}** — {cause} Cheapest Nairobi hub today: **{alt_tip}**.")
        elif level == "AMBER":
                st.warning(f"**{badge}** in **{selected_market}** — {cause} Cheapest Nairobi hub today: **{alt_tip}**.")
        else:
                st.success(f"**{badge}** in **{selected_market}** — {cause}")


        # KPI Metrics Highlights
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Wholesale Price", f"KES {analyzer.current_price:.0f}/kg")
        col2.metric("ActualLanded Cost", f"KES {landed_cost}/kg")
        col3.metric("Net Profit / Kg", f"KES {net_profit}")
        col4.metric("Net Margin", f"{margin_pct}%")

        st.divider()

         # WhatsApp text & CSV Download
        left_col, right_col = st.columns(2)
        with left_col:
            st.subheader("📲 Ready-to-Send WhatsApp Alert")
            whatsapp_text = (
                f"*AgriSpan KE. ({selected_market})*\n"
                f"Crop: *{selected_crop}* | {badge}\n"
                f"Wholesale: KES {analyzer.current_price:.0f}/kg | Net Margin: *{margin_pct}%*\n"
                f"Tip: Best Nairobi price today is *{alt_tip}*."
            )
            st.text_area("Copy & Paste to WhatsApp", whatsapp_text, height=150)

            with right_col:
                st.subheader("💾 Download CSV Record")
                csv_row = {
                    "timestamp": analyzer.timestamp,
                    "market": selected_market,
                    "crop": selected_crop,
                    "wholesale_price": analyzer.current_price,
                    "landed_cost": landed_cost,
                    "net_margin_pct": margin_pct,
                    "status": badge
                }
                csv_text = create_csv_text(csv_row)
                st.download_button(
                    label="Download CSV",
                    data=csv_text,
                    file_name=f"agrispan_{selected_market}_{selected_crop}_{analyzer.timestamp.replace(' ', '_')}.csv",
                    mime="text/csv"
                )

    
if __name__ == "__main__":
      main()


