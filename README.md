# 🚀 Unsplash Scraper

A blazingly fast, highly reliable web scraper built with **Scrapy** and **Playwright** to download high-resolution original images from [Unsplash.com](https://unsplash.com). 

Because Unsplash relies heavily on JavaScript and infinite scrolling to load images, a standard scraper would fail. This scraper uses **Playwright** to navigate the site like a real human (scrolling to trigger lazy-loads) and **Scrapy's** async engine to download dozens of full-resolution images concurrently in seconds!

## ✨ Features
- **Bypasses Infinite Scroll:** Uses headless browser automation to scroll and load elements dynamically.
- **High-Resolution Quality:** Automatically parses and cleans Unsplash URLs to download the maximum, original quality resolution (not thumbnails).
- **Anti-Stuck Protection:** Built-in safeguards to gracefully stop if Unsplash stops loading images or internet drops.
- **Blazing Fast Downloads:** Web interaction and downloading are decoupled. Playwright grabs the links, and Scrapy downloads them all concurrently.

---

## 🛠️ Prerequisites

Before you begin, ensure you have the following installed on your machine:
- **Python 3.8+** (Recommended: Python 3.10+)
- **pip** (Python package installer)

---

## 💻 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/unsplash-scraper.git
   cd unsplash-scraper
   ```

2. **Set up a Virtual Environment (Recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
   ```

3. **Install Dependencies:**
   Install Scrapy, Scrapy-Playwright, and standard requirements:
   ```bash
   pip install scrapy scrapy-playwright
   ```

4. **Install Playwright Browsers:**
   Playwright requires its own set of browser binaries to simulate human interaction:
   ```bash
   playwright install chromium
   ```

---

## 🚀 Usage

1. **Navigate to the Scrapy project folder:**
   ```bash
   cd unsplash_scraper
   ```

2. **Run the Spider:**
   Use the `scrapy crawl` command and provide a `-a keyword` argument to define what you want to search for. You can optionally provide a `-a count` argument to limit how many images it downloads (default is 60).
   
   ```bash
   # Search for "cat" and download the default number of images
   scrapy crawl unsplash -a keyword="cat"

   # Search for "ocean" and download exactly 100 images
   scrapy crawl unsplash -a keyword="ocean" -a count=100
   ```

3. **View Your Pictures!** 📸
   The scraper will automatically create a folder named `unsplash_Pics` inside your project directory and save all downloaded high-resolution `.jpg` images there!

---

## 📂 Project Structure

```text
Unsplash-Scraper/
├── venv/                       # Virtual Environment
├── Scraping_Walkthrough_For_Dummies.md  # Detailed, beginner-friendly guide on how the code works
├── README.md                   # You are here!
└── unsplash_scraper/           # The Scrapy Project Folder
    ├── scrapy.cfg              # Scrapy deployment config
    ├── unsplash_Pics/          # (Auto-generated) Downloaded pictures go here
    └── unsplash_scraper/
        ├── settings.py         # Global Scrapy settings
        └── spiders/
            └── unsplash.py     # ⭐️ The main scraper code
```

---

## ⚠️ Disclaimer
This script is for educational purposes. Unsplash has an official API that you should use for large-scale production applications. Web scraping is subject to the terms of service of the target website. Use responsibly!
