"""
Module: database.py
Author: crazedinfomage369
Description: SP3 - SQLite database schema V4.0 (Bulk Insert Optimized & Fixed I/O).
"""
import sqlite3
import pandas as pd

class DatabaseManager:
    def __init__(self, db_name="real_estate_v4.db"):
        self.db_name = db_name
        self.setup_database()

    def get_connection(self):
        return sqlite3.connect(self.db_name, timeout=10)

    def setup_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS properties (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    link TEXT UNIQUE,
                    type TEXT,
                    title TEXT,
                    area REAL,
                    full_address TEXT,
                    district TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_id INTEGER,
                    total_price REAL,
                    price_per_m2 REAL,
                    listing_date TEXT,
                    scrape_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (property_id) REFERENCES properties (id)
                )
            ''')
            conn.commit()

    def insert_properties_bulk(self, properties_list):
        if not properties_list: return
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            for prop in properties_list:
                try:
                    cursor.execute('SELECT id FROM properties WHERE link = ?', (prop['link'],))
                    result = cursor.fetchone()

                    if result is None:
                        cursor.execute('''
                            INSERT INTO properties (link, type, title, area, full_address, district)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (prop['link'], prop['type'], prop['title'], prop['area'], prop['full_address'], prop['district']))
                        property_id = cursor.lastrowid
                    else:
                        property_id = result[0]

                    cursor.execute('''
                        INSERT INTO price_history (property_id, total_price, price_per_m2, listing_date)
                        VALUES (?, ?, ?, ?)
                    ''', (property_id, prop['total_price'], prop['price_per_m2'], prop['listing_date']))
                except Exception as e:
                    print(f"[DB_ERROR] Failed to save {prop['link']}: {e}")
            conn.commit()

    def export_for_analysis(self):
        with self.get_connection() as conn:
            query = '''
                SELECT p.title, p.type, p.area, p.full_address, p.district, p.link,
                       ph.total_price, ph.price_per_m2, ph.listing_date, ph.scrape_date
                FROM properties p
                JOIN price_history ph ON p.id = ph.property_id
            '''
            df = pd.read_sql_query(query, conn)
        return df
        
    def export_to_csv_json(self):
        df = self.export_for_analysis()
        if not df.empty:
            # Added utf-8-sig so Excel reads Vietnamese correctly
            df.to_csv("backup_data.csv", index=False, encoding="utf-8-sig")
            
            # Added indent=4 so JSON file is readable and properly formatted
            df.to_json("backup_data.json", orient="records", force_ascii=False, indent=4)