'''
Author: Yixin Ding

Summary:
This script implements a parallel web scraper for Fox News articles, specifically targeting China-related content. 
It uses a combination of requests and Selenium for robustness, with requests as the faster first option and Selenium as a fallback.
The script features article text caching, multi-threaded processing, keyword matching with pre-compiled regex patterns, and comprehensive logging. 
It filters articles based on China-related keywords before efficiently extracting and storing their full text.

Reference: 
https://selenium-python.readthedocs.io/;
https://www.crummy.com/software/BeautifulSoup/bs4/doc/;
https://pypi.org/project/fake-useragent/

AI used only for code comments and modifications.
'''
import pandas as pd
import requests
import logging
import time
import re
import concurrent.futures
import os
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from fake_useragent import UserAgent

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Create cache directory
cache_dir = "article_cache"
os.makedirs(cache_dir, exist_ok=True)

# Global variables
session = requests.Session()
session.headers.update({"User-Agent": UserAgent().random, "Accept": "text/html,application/xhtml+xml"})
driver_pool = []
word_pattern = re.compile(r'\b\w+\b')

def load_china_keywords(csv_file="combined_china_keywords.csv"):
    """Load keywords from CSV with fallback"""
    try:
        return pd.read_csv(csv_file)["keyword"].str.lower().tolist()
    except Exception as e:
        logging.error(f"Error loading keywords: {e}")
        return ["china", "chinese", "beijing", "xi jinping", "ccp", "taiwan", "hong kong"]

# Load keywords and compile patterns once
keywords = load_china_keywords()
keyword_patterns = [re.compile(rf'\b{re.escape(keyword)}\b') for keyword in keywords]

def normalize_text(text):
    """Clean and normalize text"""
    if not text or pd.isna(text):
        return ''
    if isinstance(text, (int, float)):
        text = str(text)
    return ' '.join(word_pattern.findall(text.lower())).strip()

def is_china_related(title, abstract):
    """Check if article is China-related"""
    combined_text = f"{normalize_text(title)} {normalize_text(abstract)}"
    return any(pattern.search(combined_text) for pattern in keyword_patterns)

def get_driver():
    """Get a Chrome driver from pool or create new one"""
    if driver_pool:
        return driver_pool.pop()
    
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    prefs = {"profile.managed_default_content_settings.images": 2}
    options.add_experimental_option("prefs", prefs)
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(15)
    return driver

def return_driver(driver, max_pool=4):
    """Return driver to pool or quit it"""
    if len(driver_pool) < max_pool:
        driver_pool.append(driver)
    else:
        try:
            driver.quit()
        except:
            pass

def extract_text_from_html(content):
    """Extract article text from HTML content"""
    soup = BeautifulSoup(content, "html.parser")
    article = soup.find('article') or soup.find('div', class_=lambda c: c and 'article' in c.lower())
    if not article:
        return None
    
    paragraphs = article.find_all('p')
    text = ' '.join(p.get_text().strip() for p in paragraphs if p.text.strip())
    return text if len(text.split()) >= 30 else None

def extract_text_from_driver(article):
    """Extract article text from Selenium element"""
    paragraphs = article.find_elements(By.TAG_NAME, "p")
    text = ' '.join(p.text.strip() for p in paragraphs if p.text.strip())
    return text if len(text.split()) >= 30 else None

def scrape_article_text(url):
    """Scrape article text with caching"""
    # Check cache
    cache_path = os.path.join(cache_dir, f"{hash(url)}.txt")
    if os.path.exists(cache_path):
        with open(cache_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    # Try requests first (faster)
    try:
        response = session.get(url, timeout=10)
        if response.status_code == 200:
            text = extract_text_from_html(response.content)
            if text:
                with open(cache_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                return text
    except:
        pass
    
    # Fall back to Selenium
    driver = None
    try:
        driver = get_driver()
        driver.get(url)
        
        wait = WebDriverWait(driver, 10)
        article = wait.until(EC.presence_of_element_located((By.TAG_NAME, "article")))
        
        text = extract_text_from_driver(article)
        if text:
            with open(cache_path, 'w', encoding='utf-8') as f:
                f.write(text)
            return text
    except:
        return None
    finally:
        if driver:
            return_driver(driver)
    
    return None

def process_article(article):
    """Process a single article"""
    url = article['web_url']
    
    if '/video/' in url:
        article['document_type'] = 'multimedia'
        article['full_text'] = ''
        return article
        
    try:
        full_text = scrape_article_text(url)
        if full_text:
            article['full_text'] = full_text
            article['snippet'] = full_text[:200]
            logging.info(f"Success: {article['headline'][:30]}...")
        else:
            article['full_text'] = ''
            article['snippet'] = ''
            logging.warning(f"Failed: {article['headline'][:30]}...")
    except Exception as e:
        article['full_text'] = ''
        article['snippet'] = ''
        logging.error(f"Error: {str(e)[:50]} - {article['headline'][:30]}...")
    
    return article

def main(input_file='all_article_foxnews2024_cleaned.csv', max_workers=6):
    """Main function to process articles"""
    # Load and filter articles
    df = pd.read_csv(input_file)
    logging.info(f"Loaded {len(df)} articles")
    
    # Filter China-related articles
    seen_urls = set()
    china_related = []
    for _, row in df.iterrows():
        url = row['web_url']
        if url in seen_urls:
            continue
        seen_urls.add(url)
        
        if is_china_related(row['headline'], row.get('abstract', '')):
            china_related.append({
                'headline': row['headline'],
                'pub_date': row['pub_date'],
                'web_url': url,
                'news_desk': row['news_desk'],
                'document_type': row['document_type'],
                'abstract': row.get('abstract', ''),
                'is_china_related': True
            })
    
    logging.info(f"Found {len(china_related)} China-related articles")
    
    # Process articles in parallel
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_article = {executor.submit(process_article, article): article for article in china_related}
        for future in concurrent.futures.as_completed(future_to_article):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                article = future_to_article[future]
                logging.error(f"Error processing {article['headline'][:30]}: {e}")
                article['full_text'] = ''
                results.append(article)
    
    # Save results
    output_df = pd.DataFrame(results)
    columns = ['headline', 'pub_date', 'web_url', 'news_desk', 'document_type', 
               'snippet', 'abstract', 'full_text', 'is_china_related']
    for col in columns:
        if col not in output_df.columns:
            output_df[col] = ''
    
    output_df = output_df[columns]
    output_file = 'China_article_foxnews2024.csv'
    output_df.to_csv(output_file, index=False)
    
    # Clean up
    for driver in driver_pool:
        try:
            driver.quit()
        except:
            pass
    
    logging.info(f"Saved {len(results)} articles to {output_file}")
    success_count = sum(1 for r in results if r.get('full_text', ''))
    logging.info(f"Successfully scraped {success_count}/{len(results)} articles ({success_count/len(results)*100:.1f}%)")

if __name__ == "__main__":
    main()