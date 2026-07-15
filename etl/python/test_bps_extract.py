import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")

from stadata import Client
client = Client(API_KEY)

# Try fetching national-level TPT from domain=0
print("=== Trying domain=0, var=1 for TPT ===")
try:
    df = client.view_dynamictable(domain="0", var="1", th="2024")
    print(f"  Shape: {df.shape if hasattr(df, 'shape') else 'N/A'}")
    print(f"  Columns: {list(df.columns) if hasattr(df, 'columns') else 'N/A'}")
    if hasattr(df, 'head'):
        print(df.head(10).to_string())
except Exception as e:
    print(f"  Error: {e}")

print("\n=== Trying domain=1100 (Aceh) for TPT ===")
try:
    df = client.view_dynamictable(domain="1100", var="1", th="2024")
    print(f"  Shape: {df.shape if hasattr(df, 'shape') else 'N/A'}")
    print(f"  Columns: {list(df.columns) if hasattr(df, 'columns') else 'N/A'}")
    if hasattr(df, 'head'):
        print(df.head(10).to_string())
except Exception as e:
    print(f"  Error: {e}")

print("\n=== Trying domain=3100 (DKI Jakarta) for UMP ===")
try:
    df = client.view_dynamictable(domain="3100", var="1", th="2024")
    print(f"  Shape: {df.shape if hasattr(df, 'shape') else 'N/A'}")
    print(f"  Columns: {list(df.columns) if hasattr(df, 'columns') else 'N/A'}")
    if hasattr(df, 'head'):
        print(df.head(10).to_string())
except Exception as e:
    print(f"  Error: {e}")

print("\n=== Trying domain=0 for PDRB (var=1) ===")
try:
    df = client.view_dynamictable(domain="0", var="1", th="2024")
    print(f"  Shape: {df.shape if hasattr(df, 'shape') else 'N/A'}")
    print(f"  Columns: {list(df.columns) if hasattr(df, 'columns') else 'N/A'}")
    if hasattr(df, 'head'):
        print(df.head(10).to_string())
except Exception as e:
    print(f"  Error: {e}")
