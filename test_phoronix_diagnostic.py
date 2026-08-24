import sys
from scrapling.fetchers import StealthyFetcher

url = "https://www.phoronix.com/news/Intel-LLM-Scaler-Muse-Glimmer"

print(f"Fetching Phoronix: {url}")
try:
    page = StealthyFetcher.fetch(url, headless=True, timeout=30000)
    print("Fetch successful!")
    print(f"Status: {page.status}")
    print(f"Title: {page.css('title::text').get()}")
    
    # Save the HTML to examine
    with open("phoronix.html", "w", encoding="utf-8") as f:
        f.write(page.body.decode("utf-8"))
        
    print("\n--- Parsing Elements ---")
    # Phoronix articles are usually inside a div with class "content"
    # let's find the content container
    content_divs = page.css(".content, article, div.article")
    print(f"Potential content divs found: {len(content_divs)}")
    
    # Let's count paragraphs in general
    p_all = page.css("p")
    print(f"Total paragraph count: {len(p_all)}")
    
    # Print the first few paragraphs
    for i, p in enumerate(p_all[:5]):
        print(f"  P {i+1}: {p.get_all_text(strip=True)}")
        
    # Get headings
    headings = page.css("h1, h2, h3")
    print(f"Headings count: {len(headings)}")
    for i, h in enumerate(headings):
        print(f"  H: {h.tag} - {h.get_all_text(strip=True)}")
        
except Exception as e:
    print(f"Error: {e}")
