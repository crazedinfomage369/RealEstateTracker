"""
Module: main.py
Author: crazedinfomage369
Description: Phase 3 - Thread-safe Integration and Unified App.
"""
import os
import sys
import threading
from scraper import HomedyScraper, BatDongSanScraper, MogiScraper
from database import DatabaseManager

def scrape_worker(scraper_instance, results_list):
    data = scraper_instance.scrape()
    results_list.extend(data)

def run_all_scrapers():
    print("\n" + "="*50)
    print("--- INITIATING MULTI-THREADED SCRAPING ---")
    print("="*50)
    
    # Updated to the 3 working scrapers
    scrapers = [HomedyScraper(), BatDongSanScraper(), MogiScraper()]
    threads = []
    all_scraped_data = []

    for scraper in scrapers:
        t = threading.Thread(target=scrape_worker, args=(scraper, all_scraped_data))
        threads.append(t)
        t.start()
        
    for t in threads: 
        t.join() 

    print(f"\n--- SCRAPING COMPLETED: {len(all_scraped_data)} properties found ---")
    
    print("[SYSTEM] Đang lưu vào Database...")
    db = DatabaseManager()
    db.insert_properties_bulk(all_scraped_data)
    
    print("[SYSTEM] Xuất file Backup JSON và CSV...")
    db.export_to_csv_json()
    print("[SYSTEM] Hoàn tất.")

def display_menu():
    print("\n" + "=" * 60)
    print("  🏡 HANOI REAL ESTATE MARKET ANALYZER (TEC004/01)  ")
    print("=" * 60)
    print("  [1] Run Web Scrapers (Requests + Selenium Multi-threading)")
    print("  [2] Launch Market Analyzer & AI Dashboard")
    print("  [3] Exit Application")
    print("=" * 60)

def main():
    while True:
        display_menu()
        choice = input("Enter your choice (1/2/3): ").strip()
        
        if choice == '1':
            run_all_scrapers()
        
        elif choice == '2':
            print("\n[SYSTEM] Launching Streamlit Analyzer Dashboard...")
            print("[SYSTEM] Press Ctrl+C in this terminal to shut down.")
            os.system(f"{sys.executable} -m streamlit run analyzer.py")
            break
            
        elif choice == '3':
            print("\n[SYSTEM] Shutting down. Goodbye!")
            break
            
        else:
            print("\n[WARNING] Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()