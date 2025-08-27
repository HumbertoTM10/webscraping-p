
import pandas as pd
df = pd.read_csv("data/books_requests_bs4.csv")
assert not df.empty and {"title","price_gbp","rating","url"}.issubset(df.columns)
df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
df = df.dropna(subset=["title","price_gbp"]).drop_duplicates(subset=["title","url"])
df = df[df["price_gbp"] > 0]
df.to_parquet("data/books_clean.parquet", index=False)
print("Saved -> data/books_clean.parquet, rows:", len(df))
