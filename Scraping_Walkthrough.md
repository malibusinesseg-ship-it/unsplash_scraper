# Unsplash Scraper: A Walkthrough for Dummies 🚀

Welcome! This guide explains exactly how our `unsplash.py` script works, step by step, including all the underlying functions used. It is designed to be beginner-friendly while showing you the real coding magic under the hood.

---

## 1. The Big Picture 🖼️

Think of our scraper as having two different brains working together:
1. **Scrapy:** The fast, organized manager. It handles the list of things to do, makes sure downloads happen quickly, and saves the files.
2. **Playwright:** The human simulator. It physically opens a web browser (invisibly in the background), scrolls down the page, and loads all the images exactly like a human would.

Because Unsplash uses "infinite scrolling" (where images only load when you scroll down), Scrapy couldn't do it alone. It needs Playwright to navigate the dynamic page layout!

---

## 2. Flowchart: Detailed Data Flow 🌊

Here is a visual map of how the data flows from your command line, to the website, and finally to your hard drive:

```mermaid
graph TD
    A([Start Command<br>`scrapy crawl unsplash`]) --> B[`__init__` function sets up folders]
    B --> C[`start` function creates initial Request]
    
    subgraph Playwright (The Browser Automation)
        C --> D[Playwright opens `https://unsplash.com/s/photos/...`]
        D --> E{Are there enough<br>pictures loaded?}
        E -- No --> F[`page.query_selector` looks for 'Load more']
        F --> G[`page.evaluate` scrolls to bottom]
        G --> H[`page.wait_for_timeout` waits 3s]
        H --> E
        E -- Yes --> I[`page.evaluate` grabs 'src' from all `<img>` tags]
        I --> J[`urllib.parse` cleans URLs for high-res]
        J --> K[`page.close()` closes the browser]
    end

    subgraph Scrapy (The Download Manager)
        K --> L[Yield `scrapy.Request` for each cleaned URL]
        L --> M[Scrapy downloads all URLs concurrently]
        M --> N[`save_image` function triggered for each]
        N --> O[`f.write` saves binary data to `.jpg`]
    end
    
    O --> P([Finished!])
```

---

## 3. Code Breakdown & Functions: Step-by-Step 🕵️‍♂️

Let's walk through what the `unsplash.py` code is actually doing under the hood, focusing on the specific functions that make it work!

### Step 1: Setting up the Rules
At the top of the file, we have a dictionary called `custom_settings`. 
- **`USER_AGENT`**: This is a fake ID card. We tell Unsplash, *"Hey, I'm just a regular person using Chrome on a Mac!"* This prevents them from blocking us as a bot.
- **`ROBOTSTXT_OBEY = False`**: We tell Scrapy to ignore the website's `robots.txt` file which usually restricts automated scripts.

### Step 2: The `__init__` Function (Preparation)
When you run the command `scrapy crawl unsplash -a keyword="bikini"`, this initialization function runs first.
- **`os.getcwd()`**: Grabs your "Current Working Directory" (the folder you ran the command from).
- **`os.path.join()`**: Safely merges your current folder path with the name `'unsplash_Pics'`.
- **`os.makedirs(self.save_dir)`**: Physically creates the folder on your computer if it doesn't already exist.

### Step 3: The `start` Function (Opening the Page)
This function kick-starts the scraping process.
- It builds the URL dynamically: `f"https://unsplash.com/s/photos/{self.keyword}"`.
- **`yield scrapy.Request(...)`**: This tells Scrapy to schedule a visit to the URL.
- Inside the request, we pass `meta={"playwright": True}`. This is the secret sauce that tells Scrapy, *"Don't just fetch the HTML, actually open a browser and let Playwright handle it."*
- We also use **`PageMethod("wait_for_load_state", "networkidle")`**, which tells the browser to wait until the internet connection settles down (meaning the page has fully loaded) before proceeding.

### Step 4: The `parse` Function (The Magic Loop)
This is the heart of the script. Playwright has the page open, and now we need to collect the image links. Unsplash only loads ~20 images at first. If you asked for 50, we need to scroll.

**The While Loop:**
The script starts a loop: `while len(image_urls) < self.count:`
1. **Find Pictures:** It runs a tiny piece of Javascript inside the browser using **`await page.evaluate(...)`**. Inside this Javascript, **`document.querySelectorAll('figure img')`** grabs every single picture container on the screen, and we extract their `.src` attributes.
2. **Clean the Links:** Unsplash image links are messy and squished for thumbnails (e.g., `?w=400&q=80`). We use **`urllib.parse.urlparse()`** to break the URL into parts, remove the sizing parameters, and then stitch it back together with **`urllib.parse.urlunparse()`**. This guarantees we get the maximum, original quality image!
3. **Scroll Down:** If we don't have 50 yet, we look for a 'Load more' button using **`await page.query_selector("button:has-text('Load more')")`**. If it exists, we click it. Otherwise, we tell the browser to scroll to the very bottom using `window.scrollBy`. 
4. **Wait:** We pause the script using **`await page.wait_for_timeout(3000)`** to give Unsplash 3 seconds to load the new pictures.
5. **Anti-Stuck Protection:** If the internet is slow or Unsplash stops giving pictures, the script compares the number of images it had *before* scrolling to the number it has *after*. If they are the same 3 times in a row, the `break` command triggers to safely escape the loop.

### Step 5: Passing the Baton to Scrapy
Once Playwright has successfully collected the 50 high-quality links, it completely closes the browser using **`await page.close()`** to free up your computer's memory.

Now, it hands those 50 links back to Scrapy using **`yield scrapy.Request(img_url, callback=self.save_image)`**. By yielding them back to Scrapy instead of downloading them one-by-one in a loop, Scrapy can download all 50 of them *simultaneously* using its asynchronous downloader!

### Step 6: The `save_image` Function (Writing to Disk)
As soon as Scrapy finishes downloading a picture, it triggers this final callback function.
- It grabs the `index` (the number 0 through 49) that we passed along with the request.
- It builds the file path (e.g., `unsplash_Pics/0.jpg`).
- **`open(file_path, 'wb')`**: Opens a file in `wb` (Write Binary) mode.
- **`f.write(response.body)`**: Takes the raw binary data (the actual picture file) from the internet and writes it directly to your hard drive.

---

## 4. Tips & Tricks for Coding Like a Pro 💡

Here are some advanced concepts used in this code that you can apply to future projects:

> [!TIP]
> **Use Asynchronous Code (`async` / `await`)**
> Notice how almost every Playwright command has `await` in front of it? Web scraping involves a lot of waiting (waiting for pages to load, waiting for buttons to appear). `await` tells Python, *"Go do something else while we wait for this to finish."* This prevents your entire program from freezing up!

> [!TIP]
> **Graceful Failure (Anti-Infinite Loops)**
> Never trust a website to behave perfectly. Our `stuck_attempts` counter is a classic programming trick. If the `while` loop runs but the data doesn't change, we forcefully `break` the loop. Always build "escape hatches" into your `while` loops!

> [!TIP]
> **Delegate Heavy Lifting**
> Notice how we didn't use Python to find the images? We used `page.evaluate()` to run JavaScript *inside the browser*. JavaScript is infinitely faster at reading a webpage's structure (the DOM) than Python is. Let the browser do what it does best!

> [!TIP]
> **Clean Your Data Early**
> We used the built-in `urllib.parse` library to strip query parameters off the URL *before* we downloaded the image. Always sanitize and clean your data as early in the pipeline as possible. It saves bandwidth and prevents errors down the line.
