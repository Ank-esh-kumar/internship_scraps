import requests
from bs4 import BeautifulSoup
import csv
import sys
import urllib.parse

def scrape_mdcomputers(search_term):
    print(f"Scraping MDComputers for: {search_term}")
    
    # URL encode the search term to handle spaces and special characters properly
    encoded_term = urllib.parse.quote(search_term)
    url = f"https://mdcomputers.in/?route=product/search&search={encoded_term}"
    
    # We use a standard User-Agent so we don't get blocked immediately by basic bot protection
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching the page: {e}")
        print("Note: MDComputers uses Cloudflare. If you keep getting blocked (Error 403), consider using the 'cloudscraper' library instead of 'requests'.")
        sys.exit(1)

    soup = BeautifulSoup(response.text, 'html.parser')
    
    # MDComputers lists products inside a container typically with a class like 'product-layout'
    products = soup.find_all('div', class_='product-layout')
    
    if not products:
        print("No products found. The search may have returned 0 results, the HTML structure might have changed, or Cloudflare blocked the request.")
        return

    extracted_data = []

    for item in products:
        # Extract product name
        name_elem = item.find('h4')
        if not name_elem:
            # Fallback for OpenCart standard class
            name_elem = item.find(class_='name')
        
        name = name_elem.text.strip() if name_elem else "Unknown Product"
        
        # Extract product link
        link_elem = name_elem.find('a') if name_elem else None
        link = link_elem['href'] if link_elem and 'href' in link_elem.attrs else "No link"

        # Extract product price
        price_new = item.find('span', class_='price-new')
        price_normal = item.find('p', class_='price')
        
        if price_new:
            price = price_new.text.strip()
        elif price_normal:
            # Sometimes prices are directly inside the .price paragraph
            # We split by newline to avoid picking up the 'Tax' text if it's there
            price = price_normal.text.strip().split('\n')[0].strip()
        else:
            price = "Price not found"

        extracted_data.append({
            'Name': name,
            'Price': price,
            'Link': link
        })

    # Output to console
    print(f"\nFound {len(extracted_data)} products.\n")
    for i, data in enumerate(extracted_data, 1):
        print(f"{i}. {data['Name']}")
        print(f"   Price: {data['Price']}")
        print(f"   Link:  {data['Link']}\n")

    # Save to CSV
    csv_filename = f"mdcomputers_{search_term.replace(' ', '_')}.csv"
    with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['Name', 'Price', 'Link'])
        writer.writeheader()
        writer.writerows(extracted_data)
        
    print(f"Saved results to {csv_filename}")

if __name__ == "__main__":
    # Default search query if none is provided via command line arguments
    search_query = "external harddrive"
    if len(sys.argv) > 1:
        search_query = " ".join(sys.argv[1:])
        
    scrape_mdcomputers(search_query)
