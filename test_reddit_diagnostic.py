import sys
from scrapling.fetchers import StealthyFetcher

print("Fetching Reddit...")
try:
    page = StealthyFetcher.fetch("https://www.reddit.com/r/artificial/", headless=True, timeout=60000)
    print("Fetched successfully!")
    print(f"Status: {page.status}")
    print(f"URL: {page.url}")
    print(f"Title: {page.css('title::text').get()}")
    
    # Save the HTML for inspection
    with open("reddit_initial.html", "w", encoding="utf-8") as f:
        f.write(page.body.decode("utf-8"))
    
    # Let's check some selectors
    shreddit_posts = page.css("shreddit-post")
    print(f"shreddit-post count: {len(shreddit_posts)}")
    
    # Let's check for shadow hosts or general divs
    divs = page.css("div")
    print(f"div count: {len(divs)}")
    
except Exception as e:
    print(f"Error fetching: {e}")
