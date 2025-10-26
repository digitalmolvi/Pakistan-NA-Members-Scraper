# Scrapy settings for na_members project

BOT_NAME = "na_members"

SPIDER_MODULES = ["na_members.spiders"]
NEWSPIDER_MODULE = "na_members.spiders"

ADDONS = {}

# --- IMPORTANT FIXES ---
# Don't fetch/obey robots.txt (their robots returns 500)
ROBOTSTXT_OBEY = False

# Be gentle; avoid rate limiting/WAF
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 0.8

# Retry temporary server errors instead of failing fast
RETRY_HTTP_CODES = [500, 502, 503, 504]

# Realistic headers help avoid 500s on fragile servers
DEFAULT_REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# (Optional) Turn on your multi-CSV pipeline if you want separate files
#ITEM_PIPELINES = {
#    "na_members.pipelines.MultiCSVExportPipeline": 300,
#}

# Encoding for feed exports (e.g., when you use -O combined.csv)
FEED_EXPORT_ENCODING = "utf-8"
