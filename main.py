import nodriver
import argparse

user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"

# Parses card listings for a single page
# returns: List of card dicts on the page
async def handle_card_page(page: nodriver.Tab) -> list[dict]:
    cards = []

    rows = await page.select_all("div.article-row")
    for row in rows:
        new_card = {}
        new_card["name"] = (await row.query_selector("div[class*=col-seller] > a")).text
        new_card["expansion"] = (await row.query_selector("a.expansion-symbol")).attrs["aria-label"]
        new_card["language"] = (await row.query_selector("span.icon.me-2")).attrs["aria-label"]
        new_card["amount"] = (await row.query_selector("span.item-count")).text

        foil_icon = await row.query_selector("span[aria-label=Foil]")
        new_card["foil"] = foil_icon is not None

        cards.append(new_card)

    return cards

# Navigate to a user's seller page and collect all singles
# returns: List of card dicts for that user
async def handle_user(page: nodriver.Tab, username: str) -> list[dict]:
    # Open user search
    toggle_nav = await page.wait_for("button[aria-controls=offcanvas-nav]")
    await toggle_nav.click()

    user_search = await page.find("User Search", best_match=True)
    await user_search.click()

    await page

    # Search for user name
    username_input = await page.wait_for("input#username")
    await username_input.send_keys(username)

    search_btn = await page.find("Find User", best_match=True)
    await search_btn.click()

    await page

    # Open the user's singles listings
    singles = await page.wait_for("a[class*=galleryBox]")
    await singles.click()

    await page
    cards = []
    
    # Navigate through all pages and parse
    while True:
        await page.sleep(1)
        await page.wait_for("div[class*=col-seller] > a")

        cards += await handle_card_page(page)
        next_btn = await page.select("a[data-direction=next]:not(.disabled)", timeout=1)
        if next_btn is None:
            break

        await next_btn.click()
        await page

    return cards

async def main():
    parser = argparse.ArgumentParser(prog="python main.py")
    parser.add_argument("--users", nargs="+", type=ascii, help="Space-separated list of usernames whose inventory should be collected", required=True)
    parser.add_argument("--min-price", type=float, help="Minimum card price to use as a filter (not yet supported)")

    args = parser.parse_args()

    driver = await nodriver.start(headless=True, lang="en-US", browser_args=[f'--user-agent={user_agent}'])
    page = await driver.get('https://www.cardmarket.com/en/Magic')

    results = {}

    # Collect parsing results for each user
    for username in args.users:
        username = username.strip("'\"")
        results[username] = await handle_user(page, username)

    print(results)

if __name__ == '__main__':
    nodriver.loop().run_until_complete(main())