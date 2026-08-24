from scrapling.parser import Selector

with open("phoronix.html", "r", encoding="utf-8") as f:
    html = f.read()

doc = Selector(content=html)
print(f"Title: {doc.css('title::text').get()}")

# Let's search for the class containing article text on Phoronix
# In Phoronix, it is usually inside a div with class "content"
content_div = doc.css(".content")
print(f"Content div count: {len(content_div)}")

if len(content_div) > 0:
    for i, div in enumerate(content_div):
        print(f"\n--- Content Div {i} HTML snippet ---")
        print(div.html_content[:500])
        print("--- Text in Content Div ---")
        print(div.get_all_text(strip=True)[:500])
        
# Let's check for all elements with class containing 'content'
print("\nClasses on div:")
classes = set(doc.css("div::attr(class)").getall())
print([c for c in classes if c and 'content' in c])
