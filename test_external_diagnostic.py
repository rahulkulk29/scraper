import sys
from scrapling.fetchers import StealthyFetcher

url = "https://marktechpost.com/2024/08/25/a-guide-to-retrieval-augmented-generation-rag-enhancing-llms-with-external-knowledge/"

print(f"Fetching external article: {url}")
try:
    page = StealthyFetcher.fetch(url, headless=True, timeout=30000)
    print("Fetch successful!")
    print(f"Status: {page.status}")
    print(f"Title: {page.css('title::text').get()}")
    
    # Save the HTML to examine
    with open("external_article.html", "w", encoding="utf-8") as f:
        f.write(page.body.decode("utf-8"))
        
    print("Page details:")
    # Check for body/article tag
    article = page.css("article")
    print(f"Article tag count: {len(article)}")
    
    # Paragraph elements inside article
    p_tags = page.css("article p")
    print(f"Paragraphs inside article tag: {len(p_tags)}")
    
    # Headings inside article
    headings = page.css("article h1, article h2, article h3")
    print(f"Headings inside article: {len(headings)}")
    for i, h in enumerate(headings[:5]):
        print(f"  H{i+1}: {h.get_all_text(strip=True)}")
        
except Exception as e:
    print(f"Error fetching page: {e}")
