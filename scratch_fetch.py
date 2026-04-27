import re

with open("idx_tickers.txt", "r") as f:
    tickers = f.read()

with open("data/stock_list.py", "r") as f:
    code = f.read()

new_code = re.sub(
    r"IDX_STOCKS = \[\n(.*?)\]", 
    "IDX_STOCKS = [\n" + tickers + "\n]", 
    code, 
    flags=re.DOTALL
)

with open("data/stock_list.py", "w") as f:
    f.write(new_code)
print("Updated stock_list.py with 868 stocks!")
