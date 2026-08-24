from scrapling.parser import Selector

with open("reddit_initial.html", "r", encoding="utf-8") as f:
    html_content = f.read()

doc = Selector(content=html_content)
posts = doc.css("shreddit-post")

# Search for any flair elements inside shreddit-post
for i, post in enumerate(posts[:10]):
    flairs = post.css("a[href*='flair'], a[href*='flair_name']")
    if flairs:
        print(f"\nPost {i} flairs:")
        for f_el in flairs:
            print(f"  Href: {f_el.attrib.get('href')}, Text: {f_el.get_all_text(strip=True)}, Class: {f_el.attrib.get('class')}")
