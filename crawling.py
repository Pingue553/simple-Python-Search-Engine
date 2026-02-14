from bs4 import BeautifulSoup
import requests
import json
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading


# Shared request settings to avoid repeating headers/timeouts.
HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = (5, 10)

# Parallelize title fetches to reduce total wall time.
MAX_WORKERS = 8

# Thread-local storage so each worker gets its own Session.
_session_local = threading.local()


def _get_session():
    # Reuse TCP connections per thread for faster HTTP requests.
    if not hasattr(_session_local, "session"):
        session = requests.Session()
        session.headers.update(HEADERS)
        _session_local.session = session
    return _session_local.session


def scraper(url):
    try:
        response = _get_session().get(url, timeout=TIMEOUT)
        response.raise_for_status()
        return response
    except requests.exceptions.Timeout:
        print(f"Timeout occurred while trying to access {url}")
        return None
    except requests.exceptions.RequestException as e:
        print("Request failed:", e)
        return None


def scrape_links(url):
    response = scraper(url)
    if response is None:
        return None

    try:
        soup = BeautifulSoup(response.text, 'html.parser')
        links = []

        # Build links without extra string churn (no "\n" + strip).
        for a_tag in soup.find_all('a', href=True):
            full_link = makeFullLink(a_tag['href'])
            if full_link is None:
                continue
            links.append(full_link)

        return links
    except Exception as e:
        print("Error parsing HTML:", e)
        return None


def findName(url, base=None):
    if not url.startswith('http') and base is not None:
        url = urljoin(base, url)

    if not url.startswith('http'):
        return "No Title Found"

    response = scraper(url)
    if response is None:
        return "No Title Found"

    # Avoid broad exceptions by explicitly checking the h1 tag.
    soup = BeautifulSoup(response.text, 'html.parser')
    title_tag = soup.find('h1')
    if title_tag is None:
        return "No Title Found"

    title = title_tag.get_text(strip=True)
    return title or "No Title Found"


def makeJson(links):
    data = []

    # Run title fetches concurrently to reduce total runtime.
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_map = {executor.submit(findName, link): link for link in links}

        count = 0
        for future in as_completed(future_map):
            link = future_map[future]
            try:
                title = future.result()
            except Exception:
                title = "No Title Found"

            print(count, "Making data for:", title)
            data.append({
                'title': title,
                'url': link
            })
            count += 1

    with open('links.json', 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    print("Saved all results to scraped_data.json!")


def makeFullLink(url):
    if url.startswith('/wiki'):
        url = 'https://en.wikipedia.org' + url
    if not url.startswith('http'):
        return None

    return url


def webcrawler():
    with open('website.txt', 'r', encoding='utf-8') as file:
        links = []
        content = file.readline().strip()
        while content:
            links.append(content)
            content = file.readline().strip()

    for i in range(0, 100):
        if i >= len(links):
            break

        link = links[i]
        new_links = scrape_links(link)

        try:
            if new_links is None:
                continue

            links.extend(new_links)
            print(i, f":Links scraped from {link}: {len(new_links)}")
        except Exception as e:
            print(e)
            continue

    links = list(set(links))
    print(f"Total unique links scraped: {len(links)}")
    makeJson(links)


webcrawler()
