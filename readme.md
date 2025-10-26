How to Run the Pakistan NA Members Scraper (Steps Only)

Prerequisites

Have Python 3.9+ installed.

You should already have the project folder that contains scrapy.cfg and the spider na_multi_lists.

Open the project

Open a terminal.

Go to the folder that contains scrapy.cfg (your project root).

Activate your virtual environment

Activate the virtual environment you created for this project (e.g., “venv”).

You should see the environment name at the start of your terminal prompt when it’s active.

Make sure Scrapy is installed in this environment

Install Scrapy in the active environment if it isn’t already.

Ensure the project settings are used when running

Run commands from the folder that contains scrapy.cfg.

If needed, set the environment so Scrapy uses the project settings module na_members.settings for the current command.

Run the scraper to create a single CSV

Run the crawl for the spider named na_multi_lists and output a file named combined.csv in the project folder.

Confirm results

After the run completes, look for combined.csv in the project root folder.

Open it to verify it contains columns: Constituency, Name, Party, Address (Permanent/Local), Phone.

Basic troubleshooting

If Scrapy says “Spider not found”: make sure you’re in the folder with scrapy.cfg, and that the spider is named na_multi_lists.

If you see bot: scrapybot in the logs: ensure the project settings are being used (the bot name should show as na_members).

If you see HTTP 500 errors from the site: run again more gently (slow down requests) and make sure robots.txt is not being enforced.

Where the CSV goes

The CSV file is created in the same folder where you run the command (the folder that contains scrapy.cfg).

That’s it—follow the steps in order and you’ll get combined.csv with the scraped member data. 





# if you don't have a venv:
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\Activate.ps1

pip install "scrapy>=2.13"

# make a new folder for this clean project
mkdir na_scraper && cd na_scraper

# create the project in the current folder
python -m scrapy startproject na_members .


python -m scrapy crawl na_multi_lists -O combined.csv
