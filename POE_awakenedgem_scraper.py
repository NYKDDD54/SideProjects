from DrissionPage import Chromium, ChromiumOptions
import re
import time
from credentials.POE_credentials import POESESSID

co = ChromiumOptions()
co.headless()
browser = Chromium(co)
tab = browser.latest_tab
cookies = f"POESESSID={POESESSID}; domain=.pathofexile.com;"
tab.set.cookies(cookies)
league = "Keepers"
searchGemId = ['wvlM7K9PIb', 'EBoZqJPYS5', 'veZopeYWHE', 'pJYdaKbwT0', '5n4K0Q9Vua', '9zd8BqvRtK', 'LgB3qml2cn', '7nZD2dDRS5', 'EBoZqkbyS5', 'OgLrq4LgsE', 'MdYpqw7JFJ', 'd8kMKEo5UJ', 'RJE8qElaU7', 'JBEeqwMJsl', 'kykdwq2wU5', 'yYpa2yPWCR', 'veZopGgWiE', 'RJE8qwBrs7', 'EBoZqQpKS5', 'JBEeq0ERcl', '6zor06LXiG', 'eRGqwj6oFL', 'opVdlP7KUl', 'glkXBEKjIQ', '9zd8B4jOHK', 'kykdwg60T5', 'wvlMKWwnUb', 'q92dYvMlIg', '6zoa0gG6cG', '8rlEq6ynhV', 'OgLr9ed8UE', 'glkbMlV6cQ', 'OgLr9ELOHE', '3qj3ojo0T5', '4mMpZDP8F9']
linkChaosToDiv = f"https://www.pathofexile.com/trade/exchange/{league}/9z28fK"
tab.get(linkChaosToDiv)
divToChaosList = tab.s_eles("css:div.per-have span:last-child .amount").get.texts()[3:7]
divToChaos = sum(map(float, divToChaosList))/len(divToChaosList)
print(f"{'Div to Chaos Ratio:':>50} {divToChaos:<9.2f}")

for Id in searchGemId:
    gemLink = f"https://www.pathofexile.com/trade/search/{league}/{Id}"
    tab.get(gemLink)
    ifAnyResults = tab.s_ele("css:div.row.row-total").text
    if "No results found" in ifAnyResults:
        continue

    tab.ele("css:button.btn.load-more-btn").click()
    gemPrices = tab.s_eles("css:span.s.sorted.sorted-asc").get.texts()[:6]
    gemName = tab.s_ele("css:div.itemName.typeLine span.lc").text

    #print(gemPrices)
    #print(gemName)
    priceAverage = 0
    for price in gemPrices:
        if "Divine Orb" in price:
            priceAverage += int(re.search(r"(\d+)", price).group(0)) * divToChaos
        else:
            priceAverage += int(re.search(r"(\d+)", price).group(0))
    priceAverage = round(priceAverage/len(gemPrices), 1)
    print(f"{gemName:>50}" f" {priceAverage:<9}")
    time.sleep(5)