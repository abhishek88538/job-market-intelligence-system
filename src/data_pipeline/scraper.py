import requests
from bs4 import BeautifulSoup
import pandas as pd
from typing import List, Dict

class JobScraper:
    """
    Modular Job Board Web Scraper.
    Parses open web listings into standardized schema.
    """

    def __init__(self, headers: Dict[str, str] = None):
        self.headers = headers or {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        }

    def scrape_sample_html(self, html_content: str) -> List[Dict]:
        """Parse raw HTML job search results using BeautifulSoup."""
        soup = BeautifulSoup(html_content, "html.parser")
        postings = []

        cards = soup.find_all("div", class_="job-card")
        for card in cards:
            title_elem = card.find("h2", class_="title")
            company_elem = card.find("span", class_="company")
            loc_elem = card.find("span", class_="location")
            desc_elem = card.find("p", class_="summary")

            postings.append({
                "job_title": title_elem.get_text(strip=True) if title_elem else "N/A",
                "company": company_elem.get_text(strip=True) if company_elem else "N/A",
                "location": loc_elem.get_text(strip=True) if loc_elem else "N/A",
                "job_description": desc_elem.get_text(strip=True) if desc_elem else "N/A"
            })

        return postings
