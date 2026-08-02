"""
Module: scraper.py
Author: crazedinfomage369
Description: SP2 - Ultimate Anti-Bot Web Scraping Module (Speed Optimized, Fixed UC & Deduplicated).
"""
import time
import random
import re
import traceback
from datetime import datetime
from abc import ABC, abstractmethod
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import undetected_chromedriver as uc
from models import Apartment, House, Land

class BaseScraper(ABC):
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        }
        
        self.hanoi_districts = [
            "ba đình", "hoàn kiếm", "tây hồ", "long biên", "cầu giấy", "đống đa",
            "hai bà trưng", "hoàng mai", "thanh xuân", "sóc sơn", "đông anh",
            "gia lâm", "nam từ liêm", "thanh trì", "bắc từ liêm", "mê linh",
            "hà đông", "sơn tây", "ba vì", "phúc thọ", "đan phượng", "hoài đức",
            "quốc oai", "thạch thất", "chương mỹ", "thanh oai", "thường tín",
            "phú xuyên", "ứng hòa", "mỹ đức"
        ]

    def create_stealth_driver(self):
        chrome_options = Options()
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1280,720")
        chrome_options.add_argument(f"user-agent={self.headers['User-Agent']}")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_experimental_option("detach", True)
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver

    def parse_price(self, price_str):
        price_str = price_str.lower().replace(',', '.')
        try:
            if 'tỷ' in price_str or 'tỉ' in price_str:
                num = float(re.search(r"([0-9.]+)", price_str).group(1))
                return num
            elif 'triệu' in price_str:
                num = float(re.search(r"([0-9.]+)", price_str).group(1))
                return num / 1000.0
            else:
                digits = ''.join(filter(str.isdigit, price_str))
                if digits: return float(digits) / 1_000_000_000
                return 0.0
        except: 
            return 0.0

    def extract_strict_district(self, full_address):
        address_lower = full_address.lower()
        for d in self.hanoi_districts:
            if d in address_lower: return d.title()
        return None

    def wait_for_human_captcha(self, driver, site_name):
        wait_time = 0
        max_wait = 60 
        while wait_time < max_wait:
            title = driver.title.lower()
            if "just a moment" in title or "attention required" in title:
                print(f"[ACTION REQUIRED] {site_name} is checking your browser. Solve Captcha if seen. ({wait_time}s/60s)")
                time.sleep(5)
                wait_time += 5
            else:
                return True 
        print(f"[ERROR] {site_name} Captcha timeout.")
        return False

    @abstractmethod
    def scrape(self, target_listings=500): 
        pass


class HomedyScraper(BaseScraper):
    def scrape(self, target_listings=500):
        print("\n[INFO] HomedyScraper (Selenium): Initializing Stealth WebDriver...")
        base_url = "https://homedy.com/ban-nha-dat-ha-noi"
        scraped_data = []
        seen_links = set() # Rổ lọc trùng lặp
        max_pages = 50
        driver = None
        
        try:
            driver = self.create_stealth_driver()
            
            for current_page in range(1, max_pages + 1):
                if len(scraped_data) >= target_listings: break
                
                url = base_url if current_page == 1 else f"{base_url}/p{current_page}"
                driver.get(url)
                if not self.wait_for_human_captcha(driver, "Homedy"): break
                time.sleep(2) 
                
                soup = BeautifulSoup(driver.page_source, "html.parser")
                title_tags = soup.find_all('a', class_=re.compile('title'))
                
                for a_tag in title_tags:
                    if len(scraped_data) >= target_listings: break
                    
                    item = a_tag.find_parent('div') or a_tag.find_parent('li')
                    if not item: continue
                    
                    link = "https://homedy.com" + a_tag['href'] if a_tag.has_attr('href') and a_tag['href'].startswith('/') else "No Link"
                    
                    price_tag = item.find('span', class_='price')
                    price_billion = self.parse_price(price_tag.text.strip()) if price_tag else 0.0
                    
                    area_tag = item.find('span', class_='acreage')
                    area = 0.0
                    if area_tag:
                        area_match = re.search(r"([0-9.]+)", area_tag.text.replace(',', '.'))
                        if area_match: area = float(area_match.group(1))
                        
                    if price_billion < 2.0 or price_billion > 150.0 or area < 15 or area > 500: continue
                    
                    address_tag = item.find('li', class_='address')
                    full_address = ""
                    if address_tag and address_tag.has_attr('title'):
                        full_address = address_tag['title'] 
                    elif address_tag:
                        full_address = address_tag.text.strip()
                        
                    district = self.extract_strict_district(full_address)
                    if not district: continue

                    # BỘ LỌC LẤP LIẾM: Nếu link rác hoặc link đã cào rồi -> Next luôn
                    if link == "No Link" or link in seen_links:
                        continue
                    
                    seen_links.add(link)
                    
                    title = a_tag.get('title', a_tag.text.strip())
                    listing_date = datetime.now().strftime("%Y-%m-%d")

                    if "căn hộ" in title.lower() or "chung cư" in title.lower():
                        prop = Apartment(title, price_billion, area, full_address, district, link, listing_date)
                    elif "đất" in title.lower(): prop = Land(title, price_billion, area, full_address, district, link, listing_date)
                    else: prop = House(title, price_billion, area, full_address, district, link, listing_date)

                    scraped_data.append(prop.to_dict())

                print(f"  [+] Homedy Page {current_page} processed.")
            
        except Exception as e:
            print(f"[ERROR] Homedy Selenium Exception: {e}")
            traceback.print_exc()
        finally:
            if driver: driver.quit()
                
        print(f"[SUCCESS] Homedy collected {len(scraped_data)} valid listings.")
        return scraped_data


class BatDongSanScraper(BaseScraper):
    def create_uc_driver(self):
        print("\n[INFO] BatDongSan đang bị chặn. Kích hoạt undetected-chromedriver (Tối ưu tốc độ)...")
        options = uc.ChromeOptions()
        options.add_argument(f"--user-agent={self.headers['User-Agent']}")
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--no-first-run")
        options.add_argument("--window-size=1280,720")
        options.page_load_strategy = 'eager'
        options.add_argument('--blink-settings=imagesEnabled=false')
        driver = uc.Chrome(options=options, use_subprocess=True, version_main=150)
        return driver

    def scrape(self, target_listings=500):
        print("\n[INFO] BatDongSanScraper: Bắt đầu chạy...")
        base_url = "https://batdongsan.com.vn/ban-nha-dat-ha-noi"
        scraped_data = []
        seen_links = set() # Rổ lọc trùng lặp
        max_pages = 50
        driver = None
        
        try:
            driver = self.create_uc_driver()
            
            for current_page in range(1, max_pages + 1):
                if len(scraped_data) >= target_listings: break
                
                url = base_url if current_page == 1 else f"{base_url}/p{current_page}"
                driver.get(url)
                if not self.wait_for_human_captcha(driver, "BatDongSan"): break
                time.sleep(1.5) 
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                articles = soup.find_all('a', class_=re.compile('js__product-link-for-product-id'))
                if not articles: articles = soup.find_all('div', class_='re__card-info')
                if not articles:
                    print(f"[WARNING] BatDongSan page {current_page} empty. Check browser for Captcha.")
                    break

                for item in articles:
                    if len(scraped_data) >= target_listings: break
                    try:
                        link = "No Link"
                        if item.name == 'a' and item.has_attr('href'):
                            link = "https://batdongsan.com.vn" + item['href']
                        else:
                            a_tag = item.find_parent('a', class_=re.compile('js__product-link'))
                            if a_tag and a_tag.has_attr('href'):
                                link = "https://batdongsan.com.vn" + a_tag['href']

                        price_tag = item.find('span', class_=re.compile('re__card-config-price'))
                        price_billion = self.parse_price(price_tag.text.strip()) if price_tag else 0.0

                        area_tag = item.find('span', class_=re.compile('re__card-config-area'))
                        area = 0.0
                        if area_tag:
                            area_match = re.search(r"([0-9.]+)", area_tag.text.replace(',', '.'))
                            if area_match: area = float(area_match.group(1))

                        if price_billion < 2.0 or price_billion > 150.0 or area < 15 or area > 500: continue
                        
                        loc_div = item.find('div', class_='re__card-location')
                        full_address = ""
                        if loc_div:
                            span_loc = loc_div.find_all('span')
                            if len(span_loc) > 1: full_address = span_loc[1].text.strip()
                            else: full_address = loc_div.text.strip()

                        district = self.extract_strict_district(full_address)
                        if not district: continue 

                        # BỘ LỌC LẤP LIẾM
                        if link == "No Link" or link in seen_links: continue
                        seen_links.add(link)

                        title_tag = item.find('span', class_=re.compile('pr-title'))
                        if not title_tag: continue
                        title = title_tag.text.strip()

                        date_tag = item.find('span', class_=re.compile('re__card-published-info-published-at'))
                        listing_date = datetime.now().strftime("%Y-%m-%d")
                        if date_tag and date_tag.has_attr('aria-label'):
                            raw_date = date_tag['aria-label']
                            try:
                                parsed_date = datetime.strptime(raw_date, "%d/%m/%Y")
                                listing_date = parsed_date.strftime("%Y-%m-%d")
                            except Exception: pass 

                        if "căn hộ" in title.lower() or "chung cư" in title.lower():
                            prop = Apartment(title, price_billion, area, full_address, district, link, listing_date)
                        elif "đất" in title.lower(): prop = Land(title, price_billion, area, full_address, district, link, listing_date)
                        else: prop = House(title, price_billion, area, full_address, district, link, listing_date)
                        
                        scraped_data.append(prop.to_dict())
                    except Exception: continue
                
                print(f"  [+] BatDongSan Page {current_page} processed.")
                        
        except Exception as e:
            print(f"[ERROR] Selenium execution failed on BatDongSan: {e}")
            traceback.print_exc()
        finally:
            if driver: driver.quit()
        
        print(f"[SUCCESS] BatDongSan (Selenium) collected {len(scraped_data)} valid listings.")
        return scraped_data


class MogiScraper(BaseScraper):
    def scrape(self, target_listings=500):
        print("\n[INFO] MogiScraper (Selenium): Initializing Stealth WebDriver...")
        base_url = "https://mogi.vn/ha-noi/mua-nha-dat"
        scraped_data = []
        seen_links = set() # Rổ lọc trùng lặp
        max_pages = 50
        driver = None
        
        try:
            driver = self.create_stealth_driver()
            
            for current_page in range(1, max_pages + 1):
                if len(scraped_data) >= target_listings: break
                
                url = base_url if current_page == 1 else f"{base_url}?cp={current_page}"
                driver.get(url)
                if not self.wait_for_human_captcha(driver, "Mogi"): break
                time.sleep(2) 
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                title_tags = soup.find_all('h2', class_='prop-title')
                
                if not title_tags:
                    print(f"[WARNING] Mogi page {current_page} empty. Check the opened Chrome window.")
                    break

                for h2 in title_tags:
                    if len(scraped_data) >= target_listings: break
                    try:
                        article = h2.find_parent('div') or h2.find_parent('li')
                        if not article: continue
                        
                        a_tag = article.find('a', href=True)
                        if a_tag and a_tag['href'].startswith('/'): link = "https://mogi.vn" + a_tag['href']
                        elif a_tag and a_tag['href'].startswith('http'): link = a_tag['href']
                        else: link = "No Link"

                        price_tag = article.find('div', class_='price')
                        price_billion = self.parse_price(price_tag.text.strip()) if price_tag else 0.0

                        area = 0.0
                        ul_attr = article.find('ul', class_='prop-attr')
                        if ul_attr:
                            for li in ul_attr.find_all('li'):
                                if 'm' in li.text:
                                    area_match = re.search(r"([0-9.]+)", li.text.replace(',', '.'))
                                    if area_match: 
                                        area = float(area_match.group(1))
                                        break

                        if price_billion < 2.0 or price_billion > 150.0 or area < 15 or area > 500: continue
                        
                        address_tag = article.find('div', class_='prop-addr')
                        full_address = address_tag.text.strip() if address_tag else ""
                        district = self.extract_strict_district(full_address)
                        if not district: continue 

                        # BỘ LỌC LẤP LIẾM
                        if link == "No Link" or link in seen_links: continue
                        seen_links.add(link)

                        title = h2.text.strip()
                        listing_date = datetime.now().strftime("%Y-%m-%d")

                        if "căn" in title.lower() or "chung cư" in title.lower():
                            prop = Apartment(title, price_billion, area, full_address, district, link, listing_date)
                        elif "đất" in title.lower(): prop = Land(title, price_billion, area, full_address, district, link, listing_date)
                        else: prop = House(title, price_billion, area, full_address, district, link, listing_date)
                        
                        scraped_data.append(prop.to_dict())
                    except Exception: continue
                
                print(f"  [+] Mogi Page {current_page} processed.")
                        
        except Exception as e:
            print(f"[ERROR] Selenium execution failed on Mogi: {e}")
            traceback.print_exc()
        finally:
            if driver: driver.quit()
        
        print(f"[SUCCESS] Mogi (Selenium) collected {len(scraped_data)} valid listings.")
        return scraped_data