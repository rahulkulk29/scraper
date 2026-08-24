from scrapling.parser import Selector

# Read the saved HTML file
with open("reddit_initial.html", "r", encoding="utf-8") as f:
    html_content = f.read()

# Parse with Selector
doc = Selector(content=html_content)
posts = doc.css("shreddit-post")
print(f"Total posts found: {len(posts)}")

if len(posts) > 0:
    first_post = posts[0]
    print("\n--- Attributes of first shreddit-post ---")
    for attr, val in first_post.attrib.items():
        print(f"  {attr}: {val}")
        
    print("\n--- Sub-elements/Text in first shreddit-post ---")
    # Let's see some inner HTML or structure
    print("Inner text:")
    print(first_post.get_all_text(strip=True)[:500])
    
    # Check for title
    # Reddit posts usually have a link with slot="title" or class containing 'title'
    title_el = first_post.css("a[slot='title']")
    if title_el:
        print(f"Title Element Text: {title_el.get_all_text(strip=True)}")
        print(f"Title Element Href: {title_el.attrib.get('href')}")
    else:
        # fallback
        title_el = first_post.css("[feed-index] a::text")
        print(f"Alternative Title: {title_el.getall()}")
        
    # Let's inspect some tag names under first_post
    tags = set([el.tag for el in first_post.css("*")])
    print(f"Tag names present in post: {tags}")
