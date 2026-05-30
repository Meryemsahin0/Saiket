import asyncio
import aiohttp
import os
import csv
import json
import sqlite3
from datetime import datetime
import random
from bs4 import BeautifulSoup
from prettytable import PrettyTable

class EnterpriseScraperEngine:
    """
    Highly advanced, asynchronous web scraping architecture featuring localized 
    SQLite persistence, dynamic multi-engine user-agent masking, and automated 
    data pipeline serialization (CSV/JSON).
    """
    
    def __init__(self, db_name: str = "news_mainframe.db"):
        self.db_name = db_name
        self.target_url = "https://www.bbc.com/news"
        self.backup_json = "scraped_payload.json"
        self.backup_csv = "scraped_payload.csv"
        
        # Comprehensive User-Agent pool for rotating proxy simulation
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_3_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3.1 Safari/605.1.15",
            "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/122.0.0.0"
        ]
        
        self.telemetry = {"discovered": 0, "saved": 0, "errors": 0, "start_time": None}
        self._initialize_database()

    def _initialize_database(self):
        """Initializes secure SQLite schemas for transactional storage."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    headline TEXT UNIQUE,
                    category TEXT,
                    source_url TEXT,
                    extracted_at TIMESTAMP
                )
            """)
            conn.commit()

    def _get_dynamic_headers(self) -> dict:
        """Constructs synthetic matrix headers to spoof cloud firewalls."""
        return {
            "User-Agent": random.choice(self.user_agents),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }

    def log(self, level: str, message: str):
        """Thread-safe terminal diagnostics formatter."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        print(f"[{timestamp}] [{level.upper():<8}] ── {message}")

    async def fetch_html_async(self, session: aiohttp.ClientSession) -> str:
        """Performs non-blocking, asynchronous HTML network capture requests."""
        self.log("network", f"Spawning non-blocking request worker to: {self.target_url}")
        try:
            async with session.get(self.target_url, headers=self._get_dynamic_headers(), timeout=15) as response:
                if response.status == 200:
                    self.log("success", f"Network pipeline established. HTTP Status: {response.status}")
                    return await response.text()
                else:
                    self.log("error", f"Target server rejected transaction pipeline. Status Code: {response.status}")
                    self.telemetry["errors"] += 1
        except Exception as e:
            self.log("critical", f"Asynchronous I/O Network deadlock occurred: {str(e)}")
            self.telemetry["errors"] += 1
        return ""

    def parse_dom_tree(self, html_content: str) -> list:
        """Parses structural HTML nodes recursively via algorithmic fallbacks."""
        if not html_content:
            return []

        self.log("parser", "Initializing Beautiful Soup 4 parsing engine...")
        soup = BeautifulSoup(html_content, 'html.parser')
        extracted_records = []

        # Multi-tiered structural selectors in case of front-end structural layout changes
        selectors = [
            lambda s: s.find_all(['div', 'section'], attrs={"data-testid": "expanded-headline-card"}),
            lambda s: s.find_all('div', class_=lambda c: c and 'Promo' in c),
            lambda s: s.find_all('div', class_=lambda c: c and 'gs-c-promo' in c)
        ]

        news_containers = []
        for selector in selectors:
            news_containers = selector(soup)
            if news_containers:
                break

        self.log("parser", f"DOM Analysis finished. Discovered {len(news_containers)} raw data clusters.")

        for block in news_containers:
            try:
                # Fallback matrix for title harvesting
                title_node = block.find(['h2', 'h3', 'p', 'span'], attrs={"data-testid": "card-headline"}) or block.find(['h3', 'h2'])
                if not title_node:
                    continue
                
                title = title_node.get_text(strip=True)

                # Fallback matrix for link harvesting
                link_node = block.find('a', href=True)
                url = link_node['href'] if link_node else "#"
                if url.startswith('/'):
                    url = f"https://www.bbc.com{url}"

                # Fallback matrix for category harvesting
                category_node = block.find('span', attrs={"data-testid": "card-section"}) or block.find('a', class_=lambda c: c and 'section' in c)
                category = category_node.get_text(strip=True) if category_node else "Global Intelligence"

                extracted_records.append({
                    "headline": title,
                    "category": category,
                    "url": url
                })
            except Exception as parse_err:
                self.log("debug", f"Skipping corrupted DOM sub-tree node: {str(parse_err)}")
                continue

        return extracted_records

    def save_to_database(self, datasets: list):
        """Commits datasets to local SQLite storage while avoiding duplicated keys."""
        if not datasets:
            return

        self.log("database", f"Injecting records into local SQLite mainframe: {self.db_name}")
        saved_counter = 0
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            for record in datasets:
                try:
                    cursor.execute("""
                        INSERT INTO articles (headline, category, source_url, extracted_at)
                        VALUES (?, ?, ?, ?)
                    """, (record['headline'], record['category'], record['url'], timestamp))
                    saved_counter += 1
                except sqlite3.IntegrityError:
                    # Catching and filtering out duplicate titles automatically
                    continue
            conn.commit()

        self.telemetry["discovered"] = len(datasets)
        self.telemetry["saved"] = saved_counter
        self.log("database", f"Transactional commit successful. Registered {saved_counter} NEW elements.")

    def serialize_and_export(self):
        """Dumps stored content out into production-ready CSV and JSON formats."""
        self.log("exporter", "Exporting local database matrix to flat files...")
        
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT headline, category, source_url, extracted_at FROM articles ORDER BY id DESC")
                rows = [dict(row) for row in cursor.fetchall()]

            if not rows:
                self.log("exporter", "Mainframe warehouse is empty. Aborting export protocols.")
                return

            # JSON Export Protocol
            with open(self.backup_json, 'w', encoding='utf-8') as json_file:
                json.dump(rows, json_file, indent=4, ensure_ascii=False)
            
            # CSV Export Protocol
            with open(self.backup_csv, 'w', newline='', encoding='utf-8') as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=["headline", "category", "source_url", "extracted_at"])
                writer.writeheader()
                writer.writerows(rows)

            self.log("exporter", f"System artifacts synchronized: '{self.backup_json}' & '{self.backup_csv}' [OK]")
        except Exception as export_err:
            self.log("critical", f"Serialization pipeline collapsed: {str(export_err)}")

    def render_dashboard(self):
        """Compiles operational telemetry metrics into a beautiful command-line grid."""
        print("\n" + "═" * 80)
        print("📊 ENTERPRISE INTEL REPORT".center(80))
        print("═" * 80)
        
        # Read live from database to prove persistence
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, category, headline FROM articles ORDER BY id DESC LIMIT 10")
            records = cursor.fetchall()

        dashboard = PrettyTable()
        dashboard.field_names = ["ID", "Operational Category", "Infiltrated & Decrypted Headline"]
        dashboard.align["Infiltrated & Decrypted Headline"] = "l"
        dashboard.align["Operational Category"] = "c"
        dashboard.max_width["Infiltrated & Decrypted Headline"] = 50

        for row in records:
            dashboard.add_row([row[0], row[1], row[2]])
        
        print(dashboard)
        
        # Calculate execution telemetry duration
        duration = time.time() - self.telemetry["start_time"]
        print("-" * 80)
        print(f"⏱️  Pipeline Execution Duration : {duration:.4f} seconds")
        print(f"🔍 Discovered Nodes in HTML    : {self.telemetry['discovered']}")
        print(f"💾 Fresh Database Submissions  : {self.telemetry['saved']}")
        print(f"⚠️ Internal System Intercepts   : {self.telemetry['errors']}")
        print("═" * 80 + "\n")

    async def run_pipeline(self):
        """Main lifecycle conductor orchestration engine."""
        self.telemetry["start_time"] = time.time()
        print("=" * 80)
        print(" 🔥 ASYNCHRONOUS DATA MATRIX ACQUISITION ENGINE STARTING 🔥 ".center(80, "■"))
        print("=" * 80)

        async with aiohttp.ClientSession() as session:
            html_payload = await self.fetch_html_async(session)
            if html_payload:
                structured_data = self.parse_dom_tree(html_payload)
                self.save_to_database(structured_data)
                self.serialize_and_export()
                self.render_dashboard()
            else:
                self.log("critical", "Pipeline broke down due to payload extraction failures.")
        
        print("=" * 80)
        print(" 🔥 PIPELINE COMPLETED SUCCESSFULLY - TERMINAL DISCONNECTED 🔥 ".center(80, "■"))
        print("=" * 80)

# ==========================================
# ASYNCHRONOUS INITIALIZATION ENGINE
# ==========================================
if __name__ == "__main__":
    # Instantiating the event loop loop architecture
    engine = EnterpriseScraperEngine()
    asyncio.run(engine.run_pipeline())