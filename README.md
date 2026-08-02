# 🏡 Hanoi Real Estate Price Tracker & Market Analyzer (TEC004/01)

An end-to-end automated data engineering and predictive analytics pipeline for the Hanoi property market. This project automatically collects real estate listing data from public property websites, stores it in a structured database, performs market analysis, and generates interactive visualizations.

## 🚀 Features
* **OOP-Based Hybrid Scraper:** Combines `requests`/`BeautifulSoup` for static parsing and `Selenium` WebDriver with stealth configurations for dynamic, JavaScript-rendered content.
* **Multi-Threaded Execution:** Concurrent data extraction across multiple property platforms (Homedy, BatDongSan, Mogi) to bypass bottlenecks.
* **Robust Database System:** Normalized SQLite schema separating static property attributes from historical price logs.
* **Automated File I/O:** Automatic serialization and backup of raw data into `CSV` and `JSON` formats post-extraction.
* **Interactive AI Dashboard:** Built with `Streamlit`, featuring Pandas data cleaning, Matplotlib/Seaborn visual analysis (heatmaps, scatter plots), and an embedded Multiple Linear Regression model using `scikit-learn` for instant price prediction.

## 📁 Project Structure
* `models.py`: Abstract Base Classes and OOP hierarchy for Property data structures.
* `scraper.py`: Extraction logic utilizing BeautifulSoup and Selenium.
* `database.py`: SQLite connection, CRUD operations, and File I/O backups.
* `analyzer.py`: Data cleaning, Matplotlib visualizations, ML prediction, and Streamlit UI.
* `main.py`: The CLI entry point integrating thread-safe scraping and dashboard launch.

## 💻 System Requirements
* **OS:** Windows 10/11, macOS, or Linux
* **Python:** Version 3.9 or higher
* **Browser:** Google Chrome (Latest version) - Required for Selenium/Undetected-Chromedriver to function correctly.
* **Hardware:** Minimum 4GB RAM, stable internet connection for web scraping.

## 📦 Dependencies
You can install all required libraries directly using `pip` by running the following command in your terminal:

    pip install beautifulsoup4==4.12.3 selenium==4.18.1 undetected-chromedriver==3.5.5 pandas==2.2.1 streamlit==1.32.0 matplotlib==3.8.3 seaborn==0.13.2 scikit-learn==1.4.1.post1 numpy==1.26.4

## 🛠️ Installation & Setup

1. **Clone the repository:**
    git clone https://github.com/crazedinfomage369/RealEstateTracker
    cd RealEstateTracker

2. **Set up a Virtual Environment (Recommended):**
    python -m venv venv
    # On Windows:
    venv\Scripts\activate
    # On Mac/Linux:
    source venv/bin/activate

3. **Install Dependencies:** 
    (Run the pip install command from the Dependencies section above).

## 🚀 Execution Procedures & Sample Usage

The project is controlled via a centralized Command Line Interface (CLI) in `main.py`.

1. **Start the Application:**
    python main.py

2. **Sample Usage (CLI Menu):**
    Upon running `main.py`, you will see the following interactive menu:

    ============================================================
      🏡 HANOI REAL ESTATE MARKET ANALYZER (TEC004/01)  
    ============================================================
      [1] Run Web Scrapers (Requests + Selenium Multi-threading)
      [2] Launch Market Analyzer & AI Dashboard
      [3] Exit Application
    ============================================================

    * **Press `1`:** Initiates the multi-threaded scrapers. The system will launch automated, stealth Chrome instances to collect real estate data from Homedy, BatDongSan, and Mogi, then save it to SQLite and export backup `JSON/CSV` files.
    * **Press `2`:** Launches the Streamlit Dashboard. A local web server will start (usually at `http://localhost:8501`), displaying data visualizations, the property data table, and the Multiple Linear Regression AI predictor.
    * **Press `3`:** Safely shuts down the application.