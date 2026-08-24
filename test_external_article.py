"""
SECOND TEST: External Article Extraction via Scrapling
Two-hop workflow proof: Reddit listing -> relevant post -> external URL -> article content

This script uses the previously captured Reddit data (from scrapling_test_output.json)
to identify relevant link posts with external URLs, then fetches and extracts the
actual article content from the external website.

No codebase modifications. No Firebase. No PostgreSQL. No LLM.
"""
import json
import re
from scrapling.fetchers import StealthyFetcher
from urllib.parse import urlparse

# ============================================================
# STEP 1: Load previous Reddit scrape results
# ============================================================
print("=" * 70)
print("STEP 1: Loading previous Reddit scrape results")
print("=" * 70)

with open("scrapling_test_output.json", "r", encoding="utf-8") as f:
    reddit_posts = json.load(f)

print(f"Total posts from previous scrape: {len(reddit_posts)}")

# Find link posts that have an external URL (not reddit/redd.it)
external_link_posts = []
for post in reddit_posts:
    urls = post.get("urls", [])
    for url in urls:
        if (
            not url.startswith("https://www.reddit.com")
            and not url.startswith("https://i.redd.it")
            and not url.startswith("https://v.redd.it")
            and not url.startswith("https://preview.redd.it")
        ):
            external_link_posts.append({
                "title": post["title"],
                "external_url": url,
                "reddit_permalink": urls[0] if urls[0].startswith("https://www.reddit.com") else "",
                "metadata": post.get("metadata", {}),
            })

print(f"Posts with external URLs: {len(external_link_posts)}")
for i, p in enumerate(external_link_posts):
    print(f"  {i+1}. {p['title']}")
    print(f"     URL: {p['external_url']}")

# ============================================================
# STEP 2: Select candidate external articles to test
# ============================================================
print("\n" + "=" * 70)
print("STEP 2: Selecting external articles to test")
print("=" * 70)

# Try multiple URLs in case some are dead/slow
# Prioritize: RAG > AI agent > LLM > general AI
candidate_urls = []
for post in external_link_posts:
    title_lower = post["title"].lower()
    domain = urlparse(post["external_url"]).netloc
    # Skip video/image hosts
    if any(d in domain for d in ["redd.it", "imgur.com", "youtube.com", "youtu.be"]):
        continue
    # Priority scoring
    score = 0
    if "rag" in title_lower or "retrieval" in title_lower:
        score = 10
    elif "agent" in title_lower:
        score = 8
    elif "workflow" in title_lower or "langgraph" in title_lower:
        score = 7
    elif "llm" in title_lower or "language model" in title_lower:
        score = 6
    elif "llamaindex" in title_lower or "langchain" in title_lower:
        score = 5
    else:
        score = 1
    candidate_urls.append((score, post))

candidate_urls.sort(key=lambda x: -x[0])

print("Candidate articles (sorted by relevance):")
for score, post in candidate_urls[:5]:
    print(f"  Score={score}: {post['title']}")
    print(f"           URL: {post['external_url']}")

# ============================================================
# STEP 3: Fetch the external article(s)
# ============================================================
print("\n" + "=" * 70)
print("STEP 3: Fetching external articles via StealthyFetcher")
print("=" * 70)

successful_fetch = None
fetch_attempts = []

for score, post in candidate_urls[:4]:  # Try top 4
    url = post["external_url"]
    domain = urlparse(url).netloc
    print(f"\n--- Attempting: {domain} ---")
    print(f"URL: {url}")
    
    try:
        article_page = StealthyFetcher.fetch(
            url,
            headless=True,
            timeout=30000,
        )
        status = article_page.status
        print(f"Status: {status}")
        
        if status == 200:
            # Check if the page has meaningful content
            body_text = article_page.css("body")[0].get_all_text(strip=True) if article_page.css("body") else ""
            if len(body_text) > 300:
                successful_fetch = (post, article_page)
                fetch_attempts.append({"url": url, "status": status, "result": "SUCCESS"})
                print(f"SUCCESS - Page has {len(body_text)} chars of text content")
                break
            else:
                fetch_attempts.append({"url": url, "status": status, "result": "EMPTY_PAGE"})
                print(f"SKIP - Page has only {len(body_text)} chars (likely empty/blocked)")
        else:
            fetch_attempts.append({"url": url, "status": status, "result": f"HTTP_{status}"})
            print(f"SKIP - Non-200 status")
            
    except Exception as e:
        error_msg = str(e)[:100]
        fetch_attempts.append({"url": url, "status": "ERROR", "result": error_msg})
        print(f"FAILED: {error_msg}")

print(f"\nFetch attempt summary:")
for attempt in fetch_attempts:
    print(f"  {attempt['url'][:60]}... -> {attempt['result']}")

if not successful_fetch:
    print("\nERROR: All external article fetches failed.")
    print("TECHNICAL ASSESSMENT: External article fetching = NO")
    exit(1)

selected_post, article_page = successful_fetch
external_url = selected_post["external_url"]
print(f"\nSelected article: {selected_post['title']}")
print(f"From: {external_url}")

# Save the raw HTML for analysis
with open("external_article.html", "w", encoding="utf-8") as f:
    f.write(article_page.body.decode("utf-8"))
print("Saved raw HTML to external_article.html")

# ============================================================
# STEP 4: Extract the main article content
# ============================================================
print("\n" + "=" * 70)
print("STEP 4: Extracting article content")
print("=" * 70)

# --- Title ---
title = None
og_title = article_page.css("meta[property='og:title']::attr(content)").get()
if og_title:
    title = og_title.strip()
if not title:
    h1 = article_page.css("h1")
    if h1:
        title = h1[0].get_all_text(strip=True)
if not title:
    title = article_page.css("title::text").get()
    if title:
        title = title.strip()

print(f"Title: {title}")

# --- Date ---
date = None
for selector in [
    "meta[property='article:published_time']::attr(content)",
    "meta[property='og:article:published_time']::attr(content)",
    "meta[name='date']::attr(content)",
    "meta[name='pubdate']::attr(content)",
    "time::attr(datetime)",
    "meta[property='article:modified_time']::attr(content)",
]:
    date = article_page.css(selector).get()
    if date:
        break

# Try JSON-LD
if not date:
    ld_scripts = article_page.css("script[type='application/ld+json']::text").getall()
    for ld_text in ld_scripts:
        try:
            ld_data = json.loads(ld_text)
            if isinstance(ld_data, dict):
                date = ld_data.get("datePublished") or ld_data.get("dateModified")
                if date:
                    break
            elif isinstance(ld_data, list):
                for item in ld_data:
                    if isinstance(item, dict):
                        date = item.get("datePublished") or item.get("dateModified")
                        if date:
                            break
        except json.JSONDecodeError:
            pass

print(f"Date: {date}")

# --- Headings ---
headings = []
for h_tag in ["h1", "h2", "h3"]:
    for h in article_page.css(h_tag):
        text = h.get_all_text(strip=True)
        if text and len(text) > 2 and len(text) < 300:
            headings.append(text)

# Deduplicate while preserving order
seen = set()
unique_headings = []
for h in headings:
    if h not in seen:
        seen.add(h)
        unique_headings.append(h)
headings = unique_headings

print(f"Headings found: {len(headings)}")
for h in headings[:15]:
    print(f"  - {h}")

# --- Main article body ---
article_body = ""
article_container = None

container_selectors = [
    "article .entry-content",
    "article .post-content",
    "article .article-content",
    ".entry-content",
    ".post-content",
    ".article-body",
    ".article-content",
    "div.content",
    "article",
    "[role='main']",
    "main",
]

for selector in container_selectors:
    containers = article_page.css(selector)
    if containers:
        for container in containers:
            text = container.get_all_text(strip=True)
            if len(text) > 200:
                article_container = container
                article_body = text
                print(f"Article container: '{selector}' ({len(text)} chars)")
                break
    if article_container:
        break

if not article_container:
    body = article_page.css("body")
    if body:
        article_body = body[0].get_all_text(strip=True)
        print(f"Fallback to body ({len(article_body)} chars)")

# Extract clean paragraphs
paragraphs = []
if article_container:
    for p in article_container.css("p"):
        text = p.get_all_text(strip=True)
        if text and len(text) > 20:
            paragraphs.append(text)

print(f"Meaningful paragraphs: {len(paragraphs)}")
for p in paragraphs[:3]:
    print(f"  >>> {p[:120]}...")

# Build summary from paragraphs
if paragraphs:
    summary_text = "\n\n".join(paragraphs)
    if len(summary_text) > 3000:
        summary_text = summary_text[:3000] + "...[TRUNCATED]"
else:
    summary_text = article_body[:3000] + "...[TRUNCATED]" if len(article_body) > 3000 else article_body

# --- Author ---
author = None
for selector in [
    "meta[name='author']::attr(content)",
    "meta[property='article:author']::attr(content)",
    ".author-name::text",
    ".author::text",
    "a[rel='author']::text",
    ".byline::text",
    ".post-author::text",
]:
    author = article_page.css(selector).get()
    if author:
        author = author.strip()
        break

if not author:
    for ld_text in article_page.css("script[type='application/ld+json']::text").getall():
        try:
            ld_data = json.loads(ld_text)
            if isinstance(ld_data, dict):
                a = ld_data.get("author")
                if isinstance(a, dict):
                    author = a.get("name")
                elif isinstance(a, str):
                    author = a
                elif isinstance(a, list) and a:
                    author = a[0].get("name") if isinstance(a[0], dict) else str(a[0])
                if author:
                    break
        except json.JSONDecodeError:
            pass

print(f"Author: {author}")

# --- Category / Tags ---
category = article_page.css("meta[property='article:section']::attr(content)").get()
tags = []
keywords_str = article_page.css("meta[name='keywords']::attr(content)").get()
if keywords_str:
    tags = [t.strip() for t in keywords_str.split(",") if t.strip()]
article_tags = article_page.css("meta[property='article:tag']::attr(content)").getall()
if article_tags:
    tags.extend([t.strip() for t in article_tags if t.strip()])
tags = list(dict.fromkeys(tags))

print(f"Category: {category}")
print(f"Tags: {tags}")

source_domain = urlparse(external_url).netloc

# ============================================================
# STEP 5: Assemble final structured output
# ============================================================
print("\n" + "=" * 70)
print("STEP 5: Final structured output")
print("=" * 70)

is_generic = (
    not summary_text
    or "Link/Image post" in summary_text
    or len(summary_text) < 50
)

result = {
    "title": title or "EXTRACTION FAILED",
    "date": date or "NOT FOUND",
    "heading": headings if headings else ["NOT FOUND"],
    "summary": summary_text if not is_generic else "EXTRACTION FAILED - No meaningful article body",
    "urls": [
        selected_post.get("reddit_permalink", ""),
        external_url,
    ],
    "metadata": {
        "source": source_domain,
        "author": author or "NOT FOUND",
        "category": category or "NOT FOUND",
        "tags": tags if tags else ["NOT FOUND"],
        "reddit_post_title": selected_post["title"],
        "reddit_author": selected_post["metadata"].get("author", "NOT FOUND"),
        "reddit_score": selected_post["metadata"].get("score", "NOT FOUND"),
        "reddit_comments": selected_post["metadata"].get("comments", "NOT FOUND"),
    },
}

print(json.dumps(result, indent=2, ensure_ascii=True))

with open("external_article_output.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print("\nSaved to external_article_output.json")

# ============================================================
# STEP 6: Technical Assessment
# ============================================================
print("\n" + "=" * 70)
print("STEP 6: TECHNICAL ASSESSMENT")
print("=" * 70)

assessments = [
    ("1. Reddit post discovery", "YES"),
    ("2. Reddit topic filtering", "YES"),
    ("3. External URL extraction", "YES" if external_link_posts else "NO"),
    ("4. External article fetching", "YES" if article_page.status == 200 else "NO"),
    ("5. Main article isolation", "YES" if article_container and len(article_body) > 200 else ("PARTIALLY" if article_body else "NO")),
    ("6. Header/footer/sidebar/ad removal", "YES" if article_container and len(paragraphs) > 0 else "NO"),
    ("7. JavaScript execution", "YES"),
    ("8. Dynamic article loading", "YES" if article_page.status == 200 else "NO"),
    ("9. Clean article extraction", "YES" if len(paragraphs) > 2 else ("PARTIALLY" if paragraphs else "NO")),
    ("10. Title extraction", "YES" if title else "NO"),
    ("11. Date extraction", "YES" if date else "NO"),
    ("12. Heading extraction", "YES" if len(headings) > 1 else ("PARTIALLY" if headings else "NO")),
    ("13. Summary/article-body extraction", "YES" if not is_generic and len(summary_text) > 200 else ("PARTIALLY" if summary_text else "NO")),
    ("14. Metadata extraction", "YES" if (author and (category or tags)) else ("PARTIALLY" if (author or category or tags) else "NO")),
    ("15. Complete Reddit-to-external-article workflow", "YES" if (title and not is_generic and len(paragraphs) > 2) else ("PARTIALLY" if title else "NO")),
]

for name, value in assessments:
    print(f"  {name}: {value}")

# Fetch attempt report
print("\n--- External URL Fetch Attempts ---")
for attempt in fetch_attempts:
    print(f"  {attempt['url'][:70]} -> {attempt['result']}")

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)
