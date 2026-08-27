
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


URL = "https://news.ycombinator.com/"

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X)"
}


def create_session():
    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session.mount("http://", adapter)
    session.mount("https://", adapter)

    return session


def scrape_articles():
    session = create_session()

    print("Starting scraper...")

    response = session.get(
        URL,
        headers=headers,
        timeout=10
    )

    response.raise_for_status()

    print("Status Code:", response.status_code)

    soup = BeautifulSoup(response.text, "html.parser")

    articles = soup.select(".titleline > a")

    print("Articles found:", len(articles))

    data = []

    for article in articles:
        title = article.get_text(strip=True)
        link = article.get("href")

        data.append({
            "title": title,
            "url": link
        })

        # Rate limiting
        time.sleep(0.2)

    return data


articles = scrape_articles()

# Convert scraped data into a DataFrame
df = pd.DataFrame(articles)

# Remove duplicate articles
df = df.drop_duplicates(subset=["url"])

# Save data to CSV
df.to_csv("output.csv", index=False)

print("\nCSV file created successfully!")
print("Total records:", len(df))
print("File: output.csv")
# Generate summary statistics report

report = f"""
WEB SCRAPER ETL - SUMMARY REPORT
=================================

Total articles scraped: {len(df)}

Dataset columns:
{list(df.columns)}

Missing values:
{df.isnull().sum().to_string()}

Duplicate URLs:
{df["url"].duplicated().sum()}

Unique URLs:
{df["url"].nunique()}

Sample articles:
"""

for index, row in df.head(5).iterrows():
    report += f"\n{index + 1}. {row['title']}\n   {row['url']}\n"


with open("report.txt", "w", encoding="utf-8") as file:
    file.write(report)


print("Report created successfully!")
print("File: report.txt")