import scrapy
from scrapy_playwright.page import PageMethod
import os
import urllib.parse

class UnsplashSpider(scrapy.Spider):
    name = 'unsplash'

    # Add a realistic User-Agent to bypass basic bot protection
    # Removed headless and video recording settings to run quietly in background
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'ROBOTSTXT_OBEY': False,
    }

    def __init__(self, keyword=None, count=60, *args, **kwargs):
        super(UnsplashSpider, self).__init__(*args, **kwargs)
        self.keyword = keyword
        self.count = int(count)
        
        # Create the save directory inside the project folder
        self.save_dir = os.path.join(os.getcwd(), 'unsplash_Pics')
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    async def start(self):
        if not self.keyword:
            self.logger.error("Please provide a keyword! Example: scrapy crawl unsplash -a keyword=cat")
            return

        # Construct the Unsplash search URL
        url = f"https://unsplash.com/s/photos/{self.keyword}"

        yield scrapy.Request(
            url,
            meta={
                "playwright": True,
                "playwright_include_page": True,
                "playwright_page_methods": [
                    PageMethod("wait_for_load_state", "networkidle")
                ]
            }
        )

    async def parse(self, response):
        page = response.meta["playwright_page"]
        
        image_urls = []
        previous_count = 0
        stuck_attempts = 0
        
        # Loop to scroll down until we find enough images
        while len(image_urls) < self.count:
            
            # Execute Javascript in the browser to extract all image src attributes
            src_list = await page.evaluate('''() => {
                const imgs = Array.from(document.querySelectorAll('figure img'));
                return imgs.map(img => img.src);
            }''')
            
            # Process the extracted URLs
            for src in src_list:
                # We only want actual photos, not UI icons or profile pictures
                if src and 'images.unsplash.com/photo-' in src:
                    
                    # Parse the URL to remove sizing parameters (w=400, q=80, etc.)
                    parsed_url = urllib.parse.urlparse(src)
                    
                    # Reconstruct the base URL to get the original definition
                    clean_url = urllib.parse.urlunparse((parsed_url.scheme, parsed_url.netloc, parsed_url.path, '', '', ''))
                    
                    if clean_url not in image_urls:
                        image_urls.append(clean_url)
                        
                # Stop processing if we have reached the desired count
                if len(image_urls) >= self.count:
                    break
            
            # If we haven't reached the requested count, scroll down the page to trigger lazy loading
            if len(image_urls) < self.count:
                # Prevent infinite loops if Unsplash stops loading new images
                if len(image_urls) == previous_count:
                    stuck_attempts += 1
                    if stuck_attempts >= 3:
                        self.logger.warning(f"Stuck at {len(image_urls)} images. Breaking loop to prevent infinite scrolling.")
                        break
                else:
                    stuck_attempts = 0
                
                previous_count = len(image_urls)
                
                self.logger.info(f"Only found {len(image_urls)} images, scrolling down to load more...")
                
                # Unsplash sometimes requires clicking a 'Load more' button
                load_more_btn = await page.query_selector("button:has-text('Load more')")
                if load_more_btn:
                    await load_more_btn.click()
                else:
                    await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
                
                await page.wait_for_timeout(3000) # Wait for new images to fetch
                
        # Close the browser page to free up resources
        await page.close()

        self.logger.info(f"Successfully collected {len(image_urls)} image URLs. Starting downloads...")

        # Yield a new Request for each original image URL to download it
        for index, img_url in enumerate(image_urls):
            yield scrapy.Request(
                img_url,
                callback=self.save_image,
                meta={'index': index} # Pass the current index (0, 1, 2...) to the callback
            )

    def save_image(self, response):
        # Retrieve the index we passed in the meta dictionary
        index = response.meta['index']
        
        # Construct the file path: e.g., unsplash_Pics/0.jpg
        file_path = os.path.join(self.save_dir, f"{index}.jpg")
        
        # Write the binary response body directly to the image file
        with open(file_path, 'wb') as f:
            f.write(response.body)
            
        self.logger.info(f"Downloaded: {file_path}")