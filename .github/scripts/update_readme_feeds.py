from html import unescape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import re
import xml.etree.ElementTree as ET


README = Path("README.md")

FEEDS = [
    {
        "url": "https://ryanstemen.com/feed/",
        "start": "<!-- BLOG-POST-LIST:START -->",
        "end": "<!-- BLOG-POST-LIST:END -->",
    },
    {
        "url": "https://ryansleadershiplessons.substack.com/feed",
        "start": "<!-- LEADERSHIP-LESSONS-LIST:START -->",
        "end": "<!-- LEADERSHIP-LESSONS-LIST:END -->",
    },
]


def fetch_feed(url):
    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/125.0 Safari/537.36"
            ),
            "Accept": "application/rss+xml, application/xml;q=0.9, text/xml;q=0.8, */*;q=0.7",
        },
    )
    with urlopen(request, timeout=30) as response:
        return response.read()


def text(node, tag):
    child = node.find(tag)
    if child is None or child.text is None:
        return ""
    return unescape(child.text).strip()


def latest_items(url, count=5):
    root = ET.fromstring(fetch_feed(url))
    items = root.findall("./channel/item")[:count]
    rows = []
    for item in items:
        title = text(item, "title")
        link = text(item, "link")
        if title and link:
            rows.append(f"- [{title}]({link})")
    return "\n".join(rows)


def replace_section(readme, start, end, body):
    pattern = re.compile(f"{re.escape(start)}.*?{re.escape(end)}", re.DOTALL)
    replacement = f"{start}\n{body}\n{end}"
    updated, replacements = pattern.subn(replacement, readme)
    if replacements != 1:
        raise RuntimeError(f"Expected exactly one section for {start}, found {replacements}")
    return updated


def existing_section(readme, start, end):
    pattern = re.compile(f"{re.escape(start)}\n(.*?)\n{re.escape(end)}", re.DOTALL)
    match = pattern.search(readme)
    if not match:
        return ""
    return match.group(1).strip()


def main():
    readme = README.read_text(encoding="utf-8")
    for feed in FEEDS:
        try:
            body = latest_items(feed["url"])
        except (HTTPError, URLError, TimeoutError) as error:
            print(f"Could not fetch {feed['url']}: {error}. Keeping existing README section.")
            body = existing_section(readme, feed["start"], feed["end"])
        if not body:
            raise RuntimeError(f"No feed items available for {feed['url']}")
        readme = replace_section(
            readme,
            feed["start"],
            feed["end"],
            body,
        )
    README.write_text(readme, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
