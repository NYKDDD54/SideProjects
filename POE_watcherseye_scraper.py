from pathlib import Path
import requests
import json
import time
import sys
from datetime import datetime
from credentials.POE_credentials import PROXY_USERNAME, PROXY_PASSWORD, PROXY_HOST, PROXY_PORT, POESESSID

league = "Keepers"
mirror_chaos_ratio = 48100
content = ""
good_mod = {}
searched_key_list = {}
date = datetime.today().strftime("%Y-%m-%d")
url = f"https://www.pathofexile.com/api/trade/search/{league}"
url_fetch = "https://www.pathofexile.com/api/trade/fetch/"
url_exchange = f"https://www.pathofexile.com/api/trade/search/{league}"
proxies = {
    "http": f"socks5://{PROXY_USERNAME}:{PROXY_PASSWORD}@{PROXY_HOST}:{PROXY_PORT}",
    "https": f"socks5://{PROXY_USERNAME}:{PROXY_PASSWORD}@{PROXY_HOST}:{PROXY_PORT}"
}

def get_data(num_results, key, key2=""):
    if not key2:
        dict_query["query"]["stats"][0]["filters"] = [{"id":f"{key}","disabled":False}]
    else:
        dict_query["query"]["stats"][0]["filters"] = [{"id":f"{key}","disabled":False},{"id":f"{key2}","disabled":False}]
    response = ""
    result = ""
    while not response:
        try:
            r = s.post(url, proxies=proxies, json=dict_query, timeout=(5,5))
            result = r.json()
        except requests.exceptions.Timeout:
            print("Request timed out after 5 seconds. Retrying...")
            time.sleep(3)
            continue
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            time.sleep(3)
            continue
        except Exception as e:
            print(f"Unexpected error: {e}")
            time.sleep(3)
            continue

        if "result" in result:
            response = result["result"][:num_results]  #[:5]
            if not response:
                print("No results found"+"\n"f"{modifiers[key]} +"+"\n"f"{modifiers[key2]}")
                print("-" * 125)
                result = response =  "No results found"
                time.sleep(3)
                return response, result
            
        elif "error" in result:
            print(result["error"]["message"])
            sys.exit(0)
        else:
            time.sleep(3)
            print("No result returned. Try again in 6 seconds...")
            continue

        time.sleep(3)
    return response, result

def check_price(modifiers, response, key, key2=""):
    total_price = 0

    for id in response:
        result = ""

        while not result:
            result = s.get(url_fetch + id, proxies=proxies, timeout=15).json()
            time.sleep(0.6) #0.3
        currency_amount = price_in_chaos(result)
        total_price += currency_amount
        key_name = modifiers[key]
        if key2:
            key2_name = modifiers[key2]
            try:
                two_mods[key_name] += int(currency_amount)
            except:
                two_mods[key_name] = int(currency_amount)
            try:
                two_mods[key2_name] += int(currency_amount)
            except:
                two_mods[key2_name] = int(currency_amount)

            print(f"{modifiers[key]}" " +" "\n" + f"{modifiers[key2]:<105}" f"{"Price:"} {currency_amount} ""chaos")
            log = "\n" + f"{modifiers[key]}" " +" "\n" + f"{modifiers[key2]:<105}" f"{"Price:"} {currency_amount} ""chaos"
            with open(Path.cwd() / "POE_watchers" / "log" / f"log_2mods-{date}.txt", "a") as a:
                a.write(log)
        
        else:
            print(f"{modifiers[key]:<105} " f"{"Price"}: {currency_amount} ""chaos")
            log = "\n" + f"{modifiers[key]:<105}" f"{"Price:"} {currency_amount} ""chaos"
            with open(Path.cwd() / "POE_watchers" / "log" / f"log_1mod-{date}.txt", "a") as a:
                a.write(log)
        time.sleep(1) #0.3
    
    print("-" * 125)
    if key2:
        with open(Path.cwd() / "POE_watchers" / "log" / f"log_2mods-{date}.txt", "a") as a:
            a.write("\n" + "-" * 125)
    else:
        with open(Path.cwd() / "POE_watchers" / "log" / f"log_1mod-{date}.txt", "a") as a:
            a.write("\n" + "-" * 125)

    return total_price, two_mods

def price_in_chaos(result):
    currency_amount = result["result"][0]["listing"]["price"]["amount"]
    currency_type = result["result"][0]["listing"]["price"]["currency"]
    if "divine" in currency_type:
        currency_amount = currency_amount * div_chaos_ratio
    if "mirror" in currency_type:
        currency_amount = currency_amount * mirror_chaos_ratio
    return round(currency_amount,1)

dict_query = {"query":{"status":{"option":"securable"},"name":"Watcher's Eye","type":"Prismatic Jewel","stats":[{"type":"and","filters":[{"id":"explicit.stat_3357049845","disabled":False}],"disabled":False}],"filters":{"misc_filters":{"filters":{"ilvl":{"min":86,"max":None},"corrupted":{"option":"false"}},"disabled":False}}},"sort":{"price":"asc"}}

s = requests.Session()
s.cookies.set("POESESSID", f"{POESESSID}", domain=".pathofexile.com")
s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/140.0.0.0 Safari/537.36"
})

modifiers_file = Path(__file__).with_name("filtered_modifiers.json")
with modifiers_file.open("r") as f:
    modifiers = json.load(f)

print("Enter Divine to Chaos ratio:")
div_chaos_ratio = int(input())
print("Enter the price of Hellion Alpha:")
price_hellion_alpha = int(input())
print("Getting data...")
print("-" * 125)
list_mod = list(modifiers)
two_mods = {}

for key in list_mod:
    key_index = list_mod.index(key)
    for key2 in list_mod[key_index + 1:]:
        response, result = get_data(1, key, key2)
        total_price, two_mods = check_price(modifiers, response, key, key2)
        aver_price = total_price/len(response)

mods = {}
for key in list_mod:
    key_name = modifiers[key]
    response, result = get_data(10, key)
    total_price, two_mods = check_price(modifiers, response, key)
    aver_price = total_price/len(response)
    mods[key_name] = aver_price

two_mods_aver_price = {}
for key_name in two_mods:
    two_mods_aver_price[key_name] = round(two_mods[key_name]/(len(list_mod) - 1), 1)
    two_mods[key_name] = round(two_mods_aver_price[key_name]/(mods[key_name] + price_hellion_alpha), 3)

two_mods = {k:v for k, v in sorted(two_mods.items(), key=lambda item:item[1], reverse=True)}
list_two_mods = list(two_mods.values())
two_mods = {k:round(two_mods[k]/list_two_mods[-1], 3) for k in two_mods}

print(f"{"Mods":>55}{"":35}Ratio to lowest value (Average Price)")
print("-" * 125)
for key_name in two_mods:
    print(f"{key_name:^105} {two_mods[key_name]}({mods[key_name]})")
print("Done")