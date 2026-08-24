from scrapling.parser import Selector

# Read the saved HTML file
with open("reddit_initial.html", "r", encoding="utf-8") as f:
    html_content = f.read()

# Parse with Selector
doc = Selector(content=html_content)
posts = doc.css("shreddit-post")
print(f"Total posts found: {len(posts)}")

for i, post in enumerate(posts[:5]):
    print(f"\n--- Post {i} ---")
    print(f"Title: {post.attrib.get('post-title')}")
    print(f"Author: {post.attrib.get('author')}")
    print(f"Score: {post.attrib.get('score')}")
    print(f"Permalink: {post.attrib.get('permalink')}")
    
    # Check what child elements exist that might contain text
    # e.g., slot="post-media-container" or any nested divs/paragraphs
    post_text_els = post.css("div[slot='text-body'] p, div[data-click-id='body'] p, .feed-card-body p, shreddit-post p")
    print(f"Found paragraph elements: {len(post_text_els)}")
    for j, p in enumerate(post_text_els[:3]):
        print(f"  P {j}: {p.get_all_text(strip=True)}")
        
    # Let's inspect tag name hierarchy of child elements to see where body text resides
    text_container = post.css("[slot='text-body']")
    if text_container:
        print("Found text-body container!")
        print(text_container.first.get_all_text(strip=True)[:300])
    else:
        # Check all text inside
        print("Fallback text:")
        print(post.get_all_text(strip=True)[:200])
