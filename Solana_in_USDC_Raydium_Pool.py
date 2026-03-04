from soldexpy import raydium_pool
from solana.rpc.api import Client
from solders.pubkey import Pubkey # type: ignore
import base58

client = Client("https://api.mainnet-beta.solana.com")
#.get("quote_vault")
#58oQChx4yWmvKdwLLZzBi4ChoCc2fqCUWBkwMihLYQo2
pool_info = raydium_pool.get_pool_info(client=client, pool_address="A7Hj58bbvwYeYAADHSMbGHWUd5EZ2z8G8n6VLwQxJQnj")
quote_vault = pool_info.get("quote_vault")
base_vault = pool_info.get("base_vault")
supply_vault = pool_info.get("quote_mint")

quote_sol = raydium_pool.get_pool_info(client=client, pool_address="58oQChx4yWmvKdwLLZzBi4ChoCc2fqCUWBkwMihLYQo2").get("quote_vault")
base_sol = raydium_pool.get_pool_info(client=client, pool_address="58oQChx4yWmvKdwLLZzBi4ChoCc2fqCUWBkwMihLYQo2").get("base_vault")

quote_sol_key = Pubkey(quote_sol)
base_sol_key = Pubkey(base_sol)
quote_balance = client.get_token_account_balance(quote_sol_key).value.__getattribute__("ui_amount")

base_balance = client.get_token_account_balance(base_sol_key).value.__getattribute__("ui_amount")
sol_price = quote_balance / base_balance
print("SOL Price in USDC: " + str(round(sol_price, 2)))

quote_key = Pubkey(quote_vault)
base_key = Pubkey(base_vault)
# kkey = Pubkey.from_string("H13rUKCsRarATPXcaHvzCpL34e5Hkp8nZ4z5NDmopJAj")
# kkey = raydium_pool.get_market_info(client=client, market_address="H13rUKCsRarATPXcaHvzCpL34e5Hkp8nZ4z5NDmopJAj")
kkey = Pubkey(supply_vault)
supply = client.get_token_supply(kkey).value.__getattribute__("ui_amount")
# print(f"Supply: {supply}")


quote_balance = client.get_token_account_balance(quote_key).value.__getattribute__("ui_amount")
# print(quote_balance)
base_balance = client.get_token_account_balance(base_key).value.__getattribute__("ui_amount")
# print(base_balance)
price = base_balance / quote_balance * sol_price * supply
# print(price)