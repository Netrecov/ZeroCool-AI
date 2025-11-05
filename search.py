import requests
from bs4 import BeautifulSoup
import os
from datetime import datetime

KNOWLEDGE_FILE = os.path.join("data", "knowledge_base.txt")

def simple_online_search_with_snippets(query):
    try:
        url = f"https://duckduckgo.com/html/?q={query}"
        headers = {'User-Agent': 'Mozilla/5.0'}
        res = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')
        results = soup.find_all('div', {'class': 'result'}, limit=3)
        if not results:
            return []
        data = []
        for r in results:
            title_tag = r.find('a', {'class': 'result__a'})
            snippet_tag = r.find('a', {'class': 'result__snippet'}) or r.find('div', {'class': 'result__snippet'})
            title = title_tag.get_text() if title_tag else ''
            link = title_tag['href'] if title_tag else ''
            snippet = snippet_tag.get_text() if snippet_tag else ''
            data.append({'title': title, 'link': link, 'snippet': snippet})
        return data
    except Exception as e:
        return []

def zerocool_learn_from_search(query):
    results = simple_online_search_with_snippets(query)
    if not results:
        print("[ZeroCool] No search results found to learn from.")
        return
    if not os.path.exists("data"):
        os.makedirs("data")
    with open(KNOWLEDGE_FILE, 'a', encoding='utf-8') as f:
        f.write(f"\n=== Learning from search query: {query} ===\n")
        for r in results:
            f.write(f"Title: {r['title']}\nLink: {r['link']}\nSnippet: {r['snippet']}\n\n")
    print(f"[ZeroCool] Learned from {len(results)} search results.")
    with open(os.path.join("data", "zerocool_diary.txt"), "a") as diary:
        diary.write(f"[{datetime.now()}] Learned from search query: {query} with {len(results)} results.\n")
