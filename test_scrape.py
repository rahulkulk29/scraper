import argparse
from scrapling.fetchers import StealthyFetcher

def main():
    parser = argparse.ArgumentParser(description="Fetch a webpage and print its title using Scrapling.")
    parser.add_argument("url", help="The web URL to fetch")
    args = parser.parse_args()

    # Fetch the page using StealthyFetcher
    page = StealthyFetcher.fetch(args.url, headless=True)
    # Extract the <title> text (or any other selector you need)
    title = page.css('title::text').get()
    print(f"Page Title: {title}")
    # Save the full HTML of the page to a file in the repository
    output_path = "page.html"
    with open(output_path, "w", encoding="utf-8") as f:
        # page.body returns bytes; decode to string
        f.write(page.body.decode("utf-8"))
    print(f"Saved page HTML to {output_path}")

if __name__ == "__main__":
    main()
