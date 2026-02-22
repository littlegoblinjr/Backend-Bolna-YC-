import asyncio
import aiohttp 
import feedparser
from datetime import datetime
from fastapi import FastAPI
FEED_URL = "https://status.openai.com/history.rss"

app = FastAPI()

last_seen_id = None
etag = None
last_modified = None

async def check_feed():

    global last_seen_id, etag, last_modified

    headers = {}

    if etag:

        headers["If-None-Match"] = etag

    if last_modified:

        headers["If-Modified-Since"] = last_modified


    async with aiohttp.ClientSession() as session:

        async with session.get(FEED_URL, headers=headers) as resp:

            if resp.status == 304:

                print("No updates (304 not modified)")
                return

            if resp.status != 200:

                print(f"Error: {resp.status}")
                return 


            etag = resp.headers.get("ETag")
            last_modified = resp.headers.get("Last-Modified")

            data = await resp.text()
            feed = feedparser.parse(data)

            if not feed.entries:
                print("No entries found")
                return

            
            latest = feed.entries[0]

            current_id = latest.id


            if last_seen_id is None:
                last_seen_id = current_id
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] Product: OpenAI API")
                print(f"Status: {latest.title}")
                print("-" * 50)
                return
                


            

            
            if current_id != last_seen_id:

                last_seen_id = current_id

                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                

                print(f"[{timestamp}] Product: OpenAI API")

                print(f"Status: {latest.title}")

                print("-" * 50)

            else:
                print("No new updates")
                return

async def watcher():

        while True:
            print("Checking for updates...")

            await check_feed()

            await asyncio.sleep(300)


@app.on_event("startup")
async def startup_event():
    asyncio.create_task(watcher())

@app.get("/")
async def health():
    return {"status": "running"}


                


            

            








