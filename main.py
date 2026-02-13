import nodriver
import argparse
import json
from asyncio.exceptions import TimeoutError

user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"

"""
Parse card listings for a single page
    returns: List of card dicts on the page
"""
async def handle_card_page(page: nodriver.Tab, min_price: float = 0) -> list[dict]:
    cards = []

    rows = await page.select_all("div.article-row")
    for row in rows:
        new_card = {}
        new_card["name"] = (await row.query_selector("div.col-seller > a")).text
        new_card["expansion"] = (await row.query_selector("a.expansion-symbol")).attrs["aria-label"]
        new_card["language"] = (await row.query_selector("span.icon.me-2")).attrs["aria-label"]
        new_card["amount"] = (await row.query_selector("span.item-count")).text

        foil_icon = await row.query_selector("span[aria-label=Foil]")
        new_card["foil"] = foil_icon is not None

        cards.append(new_card)

    return cards

"""
Navigate to a user's seller page and collect all singles
    returns: List of card dicts for that user
"""
async def handle_user(page: nodriver.Tab, username: str, min_price: float = 0) -> list[dict]:
    # Open user search
    toggle_nav = await page.wait_for("button[aria-controls=offcanvas-nav]")
    await toggle_nav.click()

    user_search = await page.find("User Search", best_match=True)
    await page.sleep(0.5)
    await user_search.click()

    await page

    # Search for user name
    username_input = await page.wait_for("input#username")
    await username_input.send_keys(username)
    await page.sleep(0.5)

    search_btn = await page.find("Find User", best_match=True)
    await search_btn.click()

    await page
    await page.sleep(2)

    # Open the user's singles listings
    attempt = 0
    retry = True
 
    singles = await page.wait_for("a[href*=Singles].galleryBox")
    await singles.click()
    retry = False
  
    await page

    # Filter by minimum price
    attempt = 0
    retry = True
    while retry:
        try:
            filter_menu_btn = await page.select("div#FilterToggle > a")
            await filter_menu_btn.click()
            await page.sleep(0.2)
            retry = False
        except:
            if attempt >= 3:
                retry = False
                print("Couldn't locate filter menu button. This is normal for window width >= 768.")
            attempt += 1

    min_price_input = await page.wait_for("input[name=minPrice]")
    await min_price_input.focus()
    await min_price_input.send_keys(str(min_price))
    await page.sleep(0.2)
    filter_btn = await page.select("input[title=Filter]")
    await filter_btn.click()

    await page

    cards = []
    
    # Navigate through all pages and parse
    while True:
        await page.sleep(1)
        await page.wait_for("div.col-seller > a")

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
    parser.add_argument("--min-price", type=float, help="Minimum card price to use as a filter")
    parser.add_argument("-o", "--output", type=ascii, help="Filepath to write the resulting json output to")

    args = parser.parse_args()

    driver = await nodriver.start(headless=True, lang="en-US", browser_args=[f'--user-agent={user_agent}'])
    page = await driver.get('https://www.cardmarket.com/en/Magic')
    await page.set_window_size(10, 10, 640, 580)

    results = {}

    cookies_btn = await page.find("Accept all Cookies", best_match=True)
    await cookies_btn.click()

    # Collect parsing results for each user
    for username in args.users:
        username = username.strip("'\"")
        results[username] = await handle_user(page, username, args.min_price)

    if args.output is not None:
        with open(args.output.strip("'\""), 'w') as out_f:
            json.dump(results, out_f)
    else:
        print(results)

if __name__ == '__main__':
    nodriver.loop().run_until_complete(main())