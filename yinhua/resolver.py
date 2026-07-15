import sys
import requests

BASE_URL = "https://www.yinhuadm.xyz"

def get_html(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        response.encoding = 'utf-8'  # Ensure correct encoding
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching data from {url}: {e}", file=sys.stderr)
        return None

def resolve_stream_urls(sources_data):
    try:
        from cloakbrowser import launch
    except ImportError:
        print("CloakBrowser is not installed. Please run 'pip install cloakbrowser' to use this feature.", file=sys.stderr)
        return sources_data
        
    print("Resolving actual video streams using CloakBrowser (this may take a while)...", file=sys.stderr)
    try:
        browser = launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        
        for source_name, episodes in sources_data.items():
            for ep in episodes:
                m3u8_url = None
                def handle_request(request):
                    nonlocal m3u8_url
                    if ".m3u8" in request.url:
                        m3u8_url = request.url

                page.on("request", handle_request)
                
                try:
                    print(f"  Fetching stream for {ep['title']} ({source_name})...", file=sys.stderr)
                    page.goto(ep['url'])
                    # Wait for network idle or timeout to allow player to request m3u8
                    page.wait_for_timeout(3500)
                except Exception as e:
                    print(f"  Error resolving stream: {e}", file=sys.stderr)
                
                page.remove_listener("request", handle_request)
                
                if m3u8_url:
                    ep['stream_url'] = m3u8_url
                    print(f"    -> Found: {m3u8_url}", file=sys.stderr)
                else:
                    print(f"    -> Not found.", file=sys.stderr)
                    
        browser.close()
    except Exception as e:
        print(f"Error launching CloakBrowser: {e}", file=sys.stderr)
        
    return sources_data
