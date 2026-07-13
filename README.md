# 🏡 Hanoi Real Estate Price Tracker & Market Analyzer (TEC004/01)

An end-to-end automated data engineering and predictive analytics pipeline for the Hanoi property market. This project automatically collects real estate listing data from public property websites, stores it in a structured database, performs market analysis, and generates interactive visualizations.

## 🚀 Features
* **OOP-Based Hybrid Scraper:** Combines `requests`/`BeautifulSoup` for static parsing and `Selenium` WebDriver with stealth configurations for dynamic, JavaScript-rendered content.
* **Multi-Threaded Execution:** Concurrent data extraction across multiple property platforms (Homedy, BatDongSan, Mogi) to bypass bottlenecks.
* **Robust Database System:** Normalized SQLite schema separating static property attributes from historical price logs.
* **Automated File I/O:** Automatic serialization and backup of raw data into `CSV` and `JSON` formats post-extraction.
* **Interactive AI Dashboard:** Built with `Streamlit`, featuring Pandas data cleaning, Matplotlib/Seaborn visual analysis (heatmaps, scatter plots), and an embedded Linear Regression model (`numpy.polyfit`) for instant price prediction.

## 📁 Project Structure
* `models.py`: Abstract Base Classes and OOP hierarchy for Property data structures.
* `scraper.py`: Extraction logic utilizing BeautifulSoup and Selenium.
* `database.py`: SQLite connection, CRUD operations, and File I/O backups.
* `analyzer.py`: Data cleaning, Matplotlib visualizations, ML prediction, and Streamlit UI.
* `main.py`: The CLI entry point integrating thread-safe scraping and dashboard launch.

## 🛠️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <YOUR_GITHUB_REPO_URL>
   cd REALESTATETRACKER