from scrapling.fetchers import StealthyFetcher

def scroll_action(page):
    print("scrolling page action...")
    for i in range(2):
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(2000)

try:
    print("Fetching Reddit with XHR capture...")
    # Capture all XHR/fetch requests
    response = StealthyFetcher.fetch(
        "https://www.reddit.com/r/artificial/", 
        headless=True, 
        timeout=60000, 
        page_action=scroll_action,
        capture_xhr=".*"
    )
    print("Finished fetch!")
    print(f"Captured XHR responses count: {len(response.captured_xhr)}")
    
    for i, xhr_resp in enumerate(response.captured_xhr[:10]):
        print(f"\nXHR {i}:")
        print(f"  URL: {xhr_resp.url}")
        print(f"  Status: {xhr_resp.status}")
        try:
            # Let's print content length/type if available
            content_type = xhr_resp.headers.get("content-type", "")
            print(f"  Content-Type: {content_type}")
            print(f"  Body length: {len(xhr_resp.body)}")
            # If it is JSON, let's print a small chunk of it
            if "json" in content_type:
                json_data = xhr_resp.json()
                print(f"  JSON keys: {list(json_data.keys()) if isinstance(json_data, dict) else 'not a dict'}")
        except Exception as e:
            print(f"  Error reading body: {e}")
            
except Exception as e:
    print(f"Error: {e}")
