import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.crawler import crawl
from src.indexer import build_index

if __name__ == "__main__":
    pages = crawl()
    print(f"\nCrawled {len(pages)} clean pages")
    print(f"Indexed {build_index()} chunks")
