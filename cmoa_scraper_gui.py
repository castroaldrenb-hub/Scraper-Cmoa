import requests
from bs4 import BeautifulSoup
import csv
import time
import re
from deep_translator import GoogleTranslator
import random
import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# --- CONFIGURATION ---
MAX_PAGES = 50  # Set to 0 for ALL pages
BATCH_SIZE = 5  # Save a new file every 5 pages

# --- FOLDER CONFIGURATION ---
user_desktop = os.path.join(os.path.expanduser("~"), "Desktop")
OUTPUT_FOLDER = os.path.join(user_desktop, "cmoa_scraper_results")

# Headers to mimic a real browser
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "ja,en-US;q=0.9,en;q=0.8"
}


class CmoaScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cmoa Publisher Scraper")
        self.root.geometry("600x500")
        self.root.resizable(True, True)

        self.is_running = False
        self.scraper_thread = None

        self.setup_ui()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title Label
        title_label = ttk.Label(main_frame, text="Cmoa Publisher Scraper", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 10))

        # Input Frame
        input_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))

        # Publisher ID Input
        pub_frame = ttk.Frame(input_frame)
        pub_frame.pack(fill=tk.X, pady=5)

        ttk.Label(pub_frame, text="Publisher ID:").pack(side=tk.LEFT)
        self.publisher_id_var = tk.StringVar(value="76")
        self.publisher_entry = ttk.Entry(pub_frame, textvariable=self.publisher_id_var, width=15)
        self.publisher_entry.pack(side=tk.LEFT, padx=(10, 0))

        # Max Pages Input
        pages_frame = ttk.Frame(input_frame)
        pages_frame.pack(fill=tk.X, pady=5)

        ttk.Label(pages_frame, text="Max Pages (0 for ALL):").pack(side=tk.LEFT)
        self.max_pages_var = tk.StringVar(value="50")
        self.max_pages_entry = ttk.Entry(pages_frame, textvariable=self.max_pages_var, width=15)
        self.max_pages_entry.pack(side=tk.LEFT, padx=(10, 0))

        # Batch Size Input
        batch_frame = ttk.Frame(input_frame)
        batch_frame.pack(fill=tk.X, pady=5)

        ttk.Label(batch_frame, text="Batch Size:").pack(side=tk.LEFT)
        self.batch_size_var = tk.StringVar(value="5")
        self.batch_size_entry = ttk.Entry(batch_frame, textvariable=self.batch_size_var, width=15)
        self.batch_size_entry.pack(side=tk.LEFT, padx=(10, 0))

        # Buttons Frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))

        self.start_button = ttk.Button(button_frame, text="Start Scraping", command=self.start_scraping)
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))

        self.stop_button = ttk.Button(button_frame, text="Stop", command=self.stop_scraping, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT)

        # Progress Bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))

        # Status Label
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var)
        self.status_label.pack(fill=tk.X, pady=(0, 5))

        # Log Output
        log_frame = ttk.LabelFrame(main_frame, text="Log Output", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Output folder info
        folder_label = ttk.Label(main_frame, text=f"Output: {OUTPUT_FOLDER}", font=("Arial", 8))
        folder_label.pack(pady=(5, 0))

    def log(self, message):
        """Add message to log output"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def clear_log(self):
        """Clear log output"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    def start_scraping(self):
        # Validate inputs
        try:
            publisher_id = int(self.publisher_id_var.get())
            if publisher_id <= 0:
                raise ValueError("Publisher ID must be positive")
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid Publisher ID: {e}")
            return

        try:
            max_pages = int(self.max_pages_var.get())
            if max_pages < 0:
                raise ValueError("Max pages cannot be negative")
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid Max Pages: {e}")
            return

        try:
            batch_size = int(self.batch_size_var.get())
            if batch_size <= 0:
                raise ValueError("Batch size must be positive")
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid Batch Size: {e}")
            return

        self.clear_log()
        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.publisher_entry.config(state=tk.DISABLED)
        self.max_pages_entry.config(state=tk.DISABLED)
        self.batch_size_entry.config(state=tk.DISABLED)

        # Start scraping in a separate thread
        self.scraper_thread = threading.Thread(
            target=self.run_scraper,
            args=(publisher_id, max_pages, batch_size),
            daemon=True
        )
        self.scraper_thread.start()

    def stop_scraping(self):
        self.is_running = False
        self.status_var.set("Stopping...")
        self.log("Stopping scraper...")

    def reset_ui(self):
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.publisher_entry.config(state=tk.NORMAL)
        self.max_pages_entry.config(state=tk.NORMAL)
        self.batch_size_entry.config(state=tk.NORMAL)
        self.progress_var.set(0)

    def run_scraper(self, publisher_id, max_pages, batch_size):
        try:
            self.scrape_cmoa_publisher(publisher_id, max_pages, batch_size)
        except Exception as e:
            self.log(f"Error: {e}")
        finally:
            self.root.after(0, self.reset_ui)
            self.root.after(0, lambda: self.status_var.set("Completed"))

    def setup_output_folder(self):
        """Creates the output folder on the Desktop and verifies permissions."""
        self.log(f"Target Folder: {OUTPUT_FOLDER}")
        try:
            if not os.path.exists(OUTPUT_FOLDER):
                os.makedirs(OUTPUT_FOLDER)
                self.log(f"Created folder: {OUTPUT_FOLDER}")
            else:
                self.log(f"Folder exists: {OUTPUT_FOLDER}")

            test_file = os.path.join(OUTPUT_FOLDER, "test_write.tmp")
            with open(test_file, 'w') as f:
                f.write("test")
            os.remove(test_file)
            return True
        except Exception as e:
            self.log(f"CRITICAL ERROR: Cannot create or write to folder. Reason: {e}")
            return False

    def get_soup(self, url):
        try:
            response = requests.get(url, headers=HEADERS)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return BeautifulSoup(response.text, 'html.parser')
        except requests.exceptions.RequestException as e:
            self.log(f"Error fetching URL: {e}")
            return None

    def save_to_csv(self, data, filename):
        if not data:
            return
        full_path = os.path.join(OUTPUT_FOLDER, filename)
        try:
            keys = ["Title (JP)", "Title (EN)", "Author", "Rating", "Reviews", "Raw Info"]
            with open(full_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(data)
            self.log(f"Saved batch to: {full_path}")
        except PermissionError:
            self.log(f"PERMISSION ERROR: The file '{filename}' is OPEN. Please CLOSE it.")
            messagebox.showwarning("Permission Error", f"The file '{filename}' is open. Please close it and click OK to retry.")
            self.save_to_csv(data, filename)

    def scrape_cmoa_publisher(self, publisher_id, max_pages, batch_size):
        if not self.setup_output_folder():
            return

        base_url = "https://www.cmoa.jp/search/publisher"

        try:
            translator = GoogleTranslator(source='ja', target='en')
        except:
            self.log("Warning: Translator failed. Translations skipped.")
            translator = None

        batch_books = []
        batch_start_page = 1
        page = 1

        self.log(f"Starting scrape for Publisher ID: {publisher_id}")
        self.log("------------------------------------------------")
        self.status_var.set(f"Scraping Publisher {publisher_id}...")

        while self.is_running:
            if max_pages > 0 and page > max_pages:
                self.log(f"Reached max page ({max_pages}). Stopping.")
                break

            if max_pages > 0:
                progress = (page / max_pages) * 100
                self.progress_var.set(progress)

            self.log(f"\n--- Scraping Page {page} ---")
            self.status_var.set(f"Scraping page {page}...")
            url = f"{base_url}/{publisher_id}/?page={page}"
            soup = self.get_soup(url)
            if not soup:
                break

            title_links = soup.find_all('a', class_='title')

            page_items_found = 0
            seen_titles_on_page = set()

            for title_link in title_links:
                if not self.is_running:
                    break

                try:
                    title = title_link.get_text(strip=True)

                    for badge in ["NEW", "無料", "完結", "立ち読み"]:
                        title = title.replace(badge, "")
                    title = title.strip()

                    if not title or title in seen_titles_on_page:
                        continue
                    seen_titles_on_page.add(title)

                    container = title_link.find_parent('li')
                    if not container:
                        container = title_link.find_parent('div', class_=re.compile("box|item|layer"))

                    if not container:
                        container = title_link.parent.parent

                    text_content = container.get_text()

                    author_name = "N/A"
                    author_regex = re.search(r'作家\s*[:：]?\s*([^\n\r　]+)', text_content)
                    if author_regex:
                        raw_author = author_regex.group(1).strip()
                        author_name = re.split(r'ジャンル|雑誌|/|出版社', raw_author)[0].strip()

                    translation = "N/A"
                    if translator:
                        try:
                            translation = translator.translate(title)
                        except:
                            translation = "Translation Error"

                    rating_match = re.search(r'[（\(]\s*(\d+(?:\.\d+)?)\s*[）\)]', text_content)
                    rating = rating_match.group(1) if rating_match else "N/A"

                    reviews_match = re.search(r'投稿数(\d+)件', text_content)
                    reviews = reviews_match.group(1) if reviews_match else "0"

                    raw_info = text_content.replace("\n", " ").strip()[:100] + "..."

                    book_data = {
                        "Title (JP)": title,
                        "Title (EN)": translation,
                        "Author": author_name,
                        "Rating": rating,
                        "Reviews": reviews,
                        "Raw Info": raw_info
                    }

                    batch_books.append(book_data)
                    page_items_found += 1
                    self.log(f"Found: {title[:20]}... (Auth: {author_name}, Rate: {rating})")

                except Exception as e:
                    continue

            if page_items_found == 0:
                self.log("No items found on this page.")
                if page == 1:
                    self.log("Checking raw HTML snippet for debugging...")
                    if soup.body:
                        self.log(soup.body.get_text()[:200])
                    break

            if page % batch_size == 0:
                filename = f"cmoa_publisher_{publisher_id}_pages_{batch_start_page}-{page}.csv"
                self.save_to_csv(batch_books, filename)
                batch_books = []
                batch_start_page = page + 1

            time.sleep(random.uniform(1.0, 2.0))
            page += 1

        if batch_books:
            filename = f"cmoa_publisher_{publisher_id}_pages_{batch_start_page}-{page-1}.csv"
            self.save_to_csv(batch_books, filename)

        self.log("\nProcess Complete!")
        self.progress_var.set(100)


def main():
    root = tk.Tk()
    app = CmoaScraperApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
