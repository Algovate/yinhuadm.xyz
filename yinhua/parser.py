import sys
import time
from bs4 import BeautifulSoup
from yinhua.resolver import BASE_URL, get_html, resolve_stream_urls

def parse_episodes(soup):
    sources_data = {}
    # Locate playback sources tabs
    play_list_tabs = soup.find('div', id='y-playList')
    source_names = []
    if play_list_tabs:
        for tab in play_list_tabs.find_all('div', class_='module-tab-item'):
            span = tab.find('span')
            if span:
                source_names.append(span.get_text(strip=True))
    
    # If no tabs found, maybe there's only one default source without a tab
    if not source_names:
        source_names = ["Default"]
        
    # Locate all play list contents
    play_lists = soup.find_all('div', class_='module-play-list')
    
    # Match sources to play lists
    for i, play_list in enumerate(play_lists):
        source_name = source_names[i] if i < len(source_names) else f"Source_{i+1}"
        episodes = []
        
        links = play_list.find_all('a', class_='module-play-list-link')
        for link in links:
            title = link.get_text(strip=True)
            href = link.get('href')
            ep_url = BASE_URL + href if href else ""
            if title and ep_url:
                episodes.append({
                    "title": title,
                    "url": ep_url
                })
        
        sources_data[source_name] = episodes
            
    return sources_data

def get_episodes(detail_url):
    """Fetches the detail page and extracts episode information by playback source."""
    html = get_html(detail_url)
    if not html:
        return {}
    soup = BeautifulSoup(html, 'html.parser')
    return parse_episodes(soup)

def parse_detail_page(detail_url, html, with_episodes=False, resolve_streams=False):
    soup = BeautifulSoup(html, 'html.parser')
    
    # Extract title
    title_div = soup.find('div', class_='module-info-heading')
    title = "Unknown"
    if title_div and title_div.find('h1'):
        title = title_div.find('h1').get_text(strip=True)
        
    # Extract cover URL
    poster_div = soup.find('div', class_='module-info-poster')
    cover_url = ""
    if poster_div:
        img = poster_div.find('img')
        if img:
            cover_url = img.get('data-original') or img.get('src') or ""
            
    # Extract status
    status = "N/A"
    info_items = soup.find_all('div', class_='module-info-item')
    for item in info_items:
        title_span = item.find('span', class_='module-info-item-title')
        if title_span and "备注" in title_span.get_text():
            content_div = item.find('div', class_='module-info-item-content')
            if content_div:
                status = content_div.get_text(strip=True)
                break
                
    video_info = {
        "title": title,
        "url": detail_url,
        "status": status,
        "cover_url": cover_url
    }
    
    if with_episodes:
        print(f"Parsing episodes for {video_info['title']}...", file=sys.stderr)
        video_info["sources"] = parse_episodes(soup)
        if resolve_streams:
            video_info["sources"] = resolve_stream_urls(video_info["sources"])
            
    return [video_info]

def parse_homepage(html, with_episodes=False, resolve_streams=False):
    soup = BeautifulSoup(html, 'html.parser')
    videos = []
    
    # The homepage has items with class 'module-poster-item'
    items = soup.find_all('a', class_='module-poster-item')
    
    for item in items:
        title = item.get('title')
        if not title:
            title_div = item.find('div', class_='module-poster-item-title')
            if title_div:
                title = title_div.get_text(strip=True)
                
        href = item.get('href')
        url = BASE_URL + href if href else ""
        
        note_div = item.find('div', class_='module-item-note')
        status = note_div.get_text(strip=True) if note_div else "N/A"
        
        img_tag = item.find('img')
        cover_url = img_tag.get('data-original') if img_tag else ""
        if not cover_url and img_tag:
            cover_url = img_tag.get('src', '')
            
        # Avoid duplicates based on URL
        if url and not any(v['url'] == url for v in videos):
            video_info = {
                "title": title or "Unknown",
                "url": url,
                "status": status,
                "cover_url": cover_url
            }
            
            if with_episodes:
                print(f"Fetching episodes for {video_info['title']}...", file=sys.stderr)
                video_info["sources"] = get_episodes(url)
                if resolve_streams:
                    video_info["sources"] = resolve_stream_urls(video_info["sources"])
                # Sleep briefly to be nice to the server
                time.sleep(0.5)
                
            videos.append(video_info)
            
    return videos

def parse_search(html):
    soup = BeautifulSoup(html, 'html.parser')
    results = []
    items = soup.find_all('div', class_='module-card-item')
    for item in items:
        # Title & URL
        title_div = item.find('div', class_='module-card-item-title')
        if title_div and title_div.find('a'):
            a_tag = title_div.find('a')
            title = a_tag.get_text(strip=True)
            href = a_tag.get('href')
            url = BASE_URL + href if href else ""
        else:
            continue
            
        # Status
        note_div = item.find('div', class_='module-item-note')
        status = note_div.get_text(strip=True) if note_div else "N/A"
        
        # Cover URL
        img = item.find('img')
        cover_url = ""
        if img:
            cover_url = img.get('data-original') or img.get('src') or ""
            
        results.append({
            "title": title,
            "url": url,
            "status": status,
            "cover_url": cover_url
        })
    return results
