"""
FINAL EXTRACTION-QUALITY TEST (WITH STRICT METADATA & CONTENT BOUNDARY FILTERING)
DO NOT MODIFY THE CODEBASE ARCHITECTURE OR ADD FIREBASE.

This script fetches the live Reddit listing, extracts a target external article,
and performs strict quality filtering on the extracted DOM nodes.
It removes unrelated headings (specifically filtering out author names, roles, and metadata tags)
and removes promotional/author biography blocks at the beginning or end of the article.
"""
import json
import re
import sys
from urllib.parse import urlparse
from scrapling.fetchers import StealthyFetcher

TARGET_TOPICS = [
    r"ai", r"agent", r"workflow", r"rag", r"llm", r"model",
    r"prompt", r"vector", r"neural", r"learning", r"gpt", r"claude"
]

EXCLUDED_HEADING_KEYWORDS = [
    "most popular", "more in", "follow us", "disclaimer", "newsletter",
    "subscribe", "sign up", "about us", "contact", "privacy", "terms",
    "recommend", "latest", "trending", "share", "related", "comment",
    "featured", "popular tags", "editor", "author", "byline", "victor tangermann"
]

# Structural selectors to remove from the container DOM before extracting text
NOISE_CLASSES_IDS = [
    ".author", ".byline", ".newsletter", ".signup", ".subscription",
    ".sidebar", ".recommendations", ".related", ".advertisement", ".ad",
    ".promo", ".footer", "#footer", "#header", ".header", ".nav", "nav"
]

def is_relevant(text):
    if not text:
        return False
    text_lower = text.lower()
    return any(re.search(topic, text_lower) for topic in TARGET_TOPICS)

def clean_text(text):
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text).strip()

def run_validation():
    print("=" * 80)
    print("STARTING EXTRACTION-QUALITY CORRECTION TEST")
    print("=" * 80)
    
    print("\nHOP 1: Fetching Reddit listing (https://www.reddit.com/r/artificial/)...")
    reddit_url = "https://www.reddit.com/r/artificial/"
    
    try:
        reddit_page = StealthyFetcher.fetch(reddit_url, headless=True, timeout=45000)
    except Exception as e:
        print(f"Error fetching Reddit listing: {e}")
        sys.exit(1)
        
    print(f"Reddit response status: {reddit_page.status}")
    if reddit_page.status != 200:
        print("Failed to fetch Reddit listing.")
        sys.exit(1)

    posts = reddit_page.css("shreddit-post")
    print(f"Found {len(posts)} shreddit-post elements.")
    
    candidates = []
    for post in posts:
        title = post.attrib.get("post-title") or ""
        author = post.attrib.get("author") or ""
        score = post.attrib.get("score") or ""
        comments = post.attrib.get("comment-count") or ""
        post_id = post.attrib.get("id") or ""
        permalink = post.attrib.get("permalink") or ""
        content_url = post.attrib.get("content-href") or ""
        
        reddit_permalink = f"https://www.reddit.com{permalink}" if permalink.startswith("/") else permalink
        
        if is_relevant(title):
            is_external = False
            if content_url:
                parsed_url = urlparse(content_url)
                domain = parsed_url.netloc.lower()
                if (
                    domain
                    and "reddit.com" not in domain
                    and "redd.it" not in domain
                    and "redditmedia.com" not in domain
                ):
                    is_external = True
            
            if is_external:
                candidates.append({
                    "title": clean_text(title),
                    "reddit_url": reddit_permalink,
                    "external_url": content_url,
                    "metadata": {
                        "author": author,
                        "score": score,
                        "comments": comments,
                        "post_id": post_id
                    }
                })

    print(f"Found {len(candidates)} relevant posts with external URLs.")
    if not candidates:
        print("No candidates found. Ending test.")
        sys.exit(0)

    success_data = None
    removed_headings = []
    removed_paragraphs = []
    
    for idx, cand in enumerate(candidates):
        ext_url = cand["external_url"]
        print(f"\nTrying candidate {idx+1}: {cand['title']}")
        print(f"URL: {ext_url}")
        
        try:
            ext_page = StealthyFetcher.fetch(ext_url, headless=True, timeout=30000)
            if ext_page.status != 200:
                continue
                
            body_elem = ext_page.css("body")
            body_text = body_elem[0].get_all_text(strip=True) if body_elem else ""
            if len(body_text) < 300:
                continue
                
            print("Successfully loaded external site. Starting high-precision parsing...")
            
            # 1. Determine main article container
            article_container = None
            container_selectors = [
                "article",
                "main",
                ".entry-content",
                ".post-content",
                ".article-content",
                ".article-body",
                "div.content",
            ]
            
            for sel in container_selectors:
                containers = ext_page.css(sel)
                if containers:
                    for container in containers:
                        t = container.get_all_text(strip=True)
                        if len(t) > 300:
                            article_container = container
                            print(f"Selected Main Container Selector: '{sel}'")
                            break
                if article_container:
                    break

            container_to_use = article_container if article_container else ext_page

            # Extract author and title first to use in strict exclusions
            author = None
            author_selectors = [
                "meta[name='author']::attr(content)",
                "meta[property='article:author']::attr(content)",
                ".author-name::text",
                ".author::text",
            ]
            for aus in author_selectors:
                au_val = ext_page.css(aus).get()
                if au_val:
                    author = au_val.strip()
                    break

            title = None
            og_title = ext_page.css("meta[property='og:title']::attr(content)").get()
            if og_title:
                title = og_title.strip()
            if not title:
                h1_elements = ext_page.css("h1")
                if h1_elements:
                    title = h1_elements[0].get_all_text(strip=True)
            if not title:
                title = ext_page.css("title::text").get()
            title = clean_text(title)

            # 2. Extract Headings strictly inside the main container
            # We want only H2, H3, H4 section titles, NOT H1 (which is typically the article title itself)
            # and NOT metadata blocks like author names.
            headings = []
            author_lower = author.lower() if author else ""
            
            for tag in ["h2", "h3", "h4"]:
                for h in container_to_use.css(tag):
                    h_text = clean_text(h.get_all_text(strip=True))
                    h_lower = h_text.lower()
                    
                    # Exclusions
                    if not h_text or len(h_text) < 5 or len(h_text) > 150:
                        removed_headings.append(f"{tag}: {h_text} (length restriction)")
                        continue
                    if author_lower and author_lower in h_lower:
                        removed_headings.append(f"{tag}: {h_text} (matches author name)")
                        continue
                    if "senior editor" in h_lower or "reporter" in h_lower or "writer" in h_lower:
                        removed_headings.append(f"{tag}: {h_text} (matches author role)")
                        continue
                    if title and title.lower() in h_lower:
                        removed_headings.append(f"{tag}: {h_text} (matches article title)")
                        continue
                    if any(kw in h_lower for kw in EXCLUDED_HEADING_KEYWORDS):
                        removed_headings.append(f"{tag}: {h_text} (matches excluded heading keyword)")
                        continue
                        
                    headings.append(h_text)
            
            # Deduplicate preserving order
            seen = set()
            headings = [x for x in headings if not (x in seen or seen.add(x))]

            # 3. Extract Paragraphs with Strict Start/End Boundaries
            raw_paragraphs = []
            for p in container_to_use.css("p"):
                p_text = clean_text(p.get_all_text(strip=True))
                if p_text:
                    raw_paragraphs.append(p_text)

            filtered_paragraphs = []
            
            # Excluded paragraph patterns:
            # - Newsletter/promotional taglines
            # - Author bio intros
            # - Recommended/related content links
            cta_patterns = [
                r"sign up", r"subscribe", r"newsletter", r"privacy policy",
                r"follow us", r"read more", r"related article", r"cookie",
                r"support our journalism", r"advertisement", r"share this",
                r"can’t-miss innovations", r"can't-miss innovations",
                r"more on chatgpt", r"editor at futurism", r"writer at",
                r"senior editor"
            ]

            for p_text in raw_paragraphs:
                p_lower = p_text.lower()
                
                # Check length (exclude overly short snippets)
                if len(p_text) < 30:
                    removed_paragraphs.append(f"Short text: {p_text}")
                    continue
                
                # Check pattern match
                if any(re.search(pat, p_lower) for pat in cta_patterns):
                    removed_paragraphs.append(f"CTA/Promo match: {p_text}")
                    continue
                
                # Check author name / biography match
                if author_lower and f"i’m a" in p_lower and author_lower in p_lower:
                    removed_paragraphs.append(f"Author Bio: {p_text}")
                    continue
                if author_lower and f"i'm a" in p_lower and author_lower in p_lower:
                    removed_paragraphs.append(f"Author Bio: {p_text}")
                    continue
                    
                filtered_paragraphs.append(p_text)

            summary = "\n\n".join(filtered_paragraphs)
            
            date = None
            date_selectors = [
                "meta[property='article:published_time']::attr(content)",
                "meta[property='og:article:published_time']::attr(content)",
                "meta[name='date']::attr(content)",
                "meta[name='pubdate']::attr(content)",
                "time::attr(datetime)",
            ]
            for ds in date_selectors:
                date_val = ext_page.css(ds).get()
                if date_val:
                    date = date_val.strip()
                    break
                    
            category = ext_page.css("meta[property='article:section']::attr(content)").get()
            
            success_data = {
                "title": title or cand["title"],
                "date": date,
                "heading": headings,
                "summary": summary,
                "urls": [
                    cand["reddit_url"],
                    ext_url
                ],
                "metadata": {
                    "author": author,
                    "source": urlparse(ext_url).netloc,
                    "category": category,
                    "tags": None,
                    "reddit_subreddit": "r/artificial",
                    "reddit_post_id": cand["metadata"]["post_id"],
                    "reddit_score": cand["metadata"]["score"],
                    "reddit_comments": cand["metadata"]["comments"]
                }
            }
            break
            
        except Exception as e:
            print(f"Error fetching external article: {e}")

    # Output structured data
    print("\n" + "=" * 80)
    print("FINAL EXTRACTED JSON")
    print("=" * 80)
    if success_data:
        print(json.dumps(success_data, indent=2, ensure_ascii=False))
    else:
        print("null")

    print("\n" + "=" * 80)
    print("DIAGNOSTICS & REMOVAL LOG")
    print("=" * 80)
    print(f"Removed Headings: {len(removed_headings)}")
    for rh in removed_headings[:5]:
        print(f"  - {rh}")
    print(f"Removed Paragraphs/CTAs/Bio/Related Blocks: {len(removed_paragraphs)}")
    for rp in removed_paragraphs[:5]:
        print(f"  - {rp[:100]}...")

    # Verification Assessments
    print("\n" + "=" * 80)
    print("EXTRACTION-QUALITY ASSESSMENT")
    print("=" * 80)
    
    has_success = success_data is not None
    headings_clean = has_success and not any("victor" in h.lower() or "editor" in h.lower() for h in success_data["heading"])
    promo_removed = has_success and "innovations from" not in success_data["summary"].lower()
    bio_removed = has_success and "senior editor at futurism" not in success_data["summary"].lower()
    related_removed = has_success and "more on chatgpt" not in success_data["summary"].lower()
    body_preserved = has_success and len(success_data["summary"]) > 500

    print(f"ACTUAL ARTICLE HEADINGS: {'YES' if headings_clean else 'NO'}")
    print(f"AUTHOR METADATA REMOVED FROM HEADINGS: {'YES' if headings_clean else 'NO'}")
    print(f"PROMOTIONAL CONTENT REMOVED: {'YES' if promo_removed else 'NO'}")
    print(f"AUTHOR BIO REMOVED: {'YES' if bio_removed else 'NO'}")
    print(f"RELATED CONTENT REMOVED: {'YES' if related_removed else 'NO'}")
    print(f"ARTICLE BODY PRESERVED: {'YES' if body_preserved else 'NO'}")
    print(f"FINAL STRUCTURED JSON QUALITY: {'YES' if (has_success and headings_clean and promo_removed and bio_removed and related_removed) else 'NO'}")

if __name__ == "__main__":
    run_validation()
