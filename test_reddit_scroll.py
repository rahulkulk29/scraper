from scrapling.fetchers import StealthyFetcher

def scroll_action(page):
    print("scrolling page action started...")
    for i in range(3):
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(2500)
        count = page.locator("shreddit-post").count()
        print(f"Scroll {i+1}: count is {count}")

try:
    print("Fetching Reddit with scrolling page_action...")
    page = StealthyFetcher.fetch(
        "https://www.reddit.com/r/artificial/", 
        headless=True, 
        timeout=60000, 
        page_action=scroll_action
    )
    print("Finished fetch!")
    posts = page.css("shreddit-post")
    print(f"Final parsed shreddit-post count: {len(posts)}")
except Exception as e:
    print(f"Error: {e}")
