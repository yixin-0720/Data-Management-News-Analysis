# **Fox News Scraper (2024)**
## **Author: Yixin Ding**  
This project automates the scraping and processing of **Fox News articles for 2024** using **ScrapeStorm API** and **Selenium** for full-text retrieval, with a focus on **China-related content analysis**.

---

## **Project Overview**
### **1. Data Collection using ScrapeStorm API**
- Uses **ScrapeStorm API** to **automate scraping** of articles from **Fox News**.
- Collects **headlines, abstracts, publication dates, web URLs** from selected **news desk categories**.
- Covers multiple sections, including:
  - **Politics**
  - **U.S.**
  - **World**
  - **Opinion**
  - **Business**
  - **Science**
  - **Technology**
- Saves **all collected and cleaned articles** in `all_article_foxnews2024_cleaned.csv`.

### **2. China-Related News Filtering**
- Uses a **predefined keyword dictionary** (`combined_china_keywords.csv`) to filter articles.
- If a **headline or abstract** contains any **China-related keywords**, the article is classified as **China-related**.
- Saves filtered articles in `China_article_foxnews2024.csv`.

### **3. Full-Text Extraction**
- **Scrape Storm API does not provide full text**, so we **scrape** full text from article pages.
- Uses **Selenium with headless Chrome** to **bypass anti-scraping mechanisms**.
- Implements **smart delays, retries, and error handling**.
- **Excludes video and multimedia content** to ensure clean text.

---

## **Installation & Setup**
Ensure you have the following installed:
- **Python 3.10+**
- **Google Chrome & ChromeDriver** (for Selenium)

Required Python libraries:
- pandas==2.2.2
- requests==2.32.2
- beautifulsoup4==4.12.3
- selenium==4.29.0
- fake-useragent==2.0.3
- tqdm==4.66.4

```bash
pip install requests pandas selenium bs4 browser_cookie3 fake_useragent tqdm
```
---

## **Scrape Storm Configuration**
	•	ScrapeStorm is an AI-powered visual web scraping tool.
	•	Replace the following in foxnews_scraper.py:
```python
API_HOST = "10.150.15.94"  # Already can't be used because of the expiration of business plan
API_PORT = "80"            
BASE_URL = f"http://{API_HOST}:{API_PORT}/rest/v1"
```
---

## **Run the script**
### **Step 1**
```bash
python foxnews_scraper_all.py
```
### **Step 2**
```bash
jupyter notebook all_data_cleaning.ipynb
```
### **Step 3**
```bash
python foxnews_filter_scrape_fulltext.py
```
