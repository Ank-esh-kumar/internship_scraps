
CSV_URL="https://raw.githubusercontent.com/datasets/s-and-p-500-companies/refs/heads/main/data/constituents.csv"



curl -s "$CSV_URL" | python3 - <<'EOF'
import csv
import sys
import re

def main():
    # Read the raw CSV data piped in from curl via standard input
    reader = csv.reader(sys.stdin)
    
    # Skip the first row since it just contains the column headers
    next(reader, None)  

    companies = []
    
    for row in reader:
        # A quick safety check to ensure the row has all the data we expect
        if len(row) < 8:
            continue
            
        company_name = row[1]
        location = row[4]
        founded_text = row[7]
        
        # Some founding dates are messy or contain notes, like "2013 (1888)"
        # We use a regular expression to find the first 4-digit number to use as our year
        year_match = re.search(r"\d{4}", founded_text)
        
        # If we found a year, convert it to a number for sorting. 
        # If no year is found, we give it a fallback of 9999 so it goes to the bottom.
        sortable_year = int(year_match.group()) if year_match else 9999
        
        # Save our parsed data as a dictionary so it's easy to read later
        companies.append({
            'sort_year': sortable_year,
            'name': company_name,
            'location': location,
            'founded_text': founded_text
        })

    # Sort our list of companies from oldest to newest based on the year we extracted
    companies.sort(key=lambda c: c['sort_year'])

    # Print out a nicely formatted header for our table
    print(f"{'Company Name':<35} | {'Location':<35} | Founded")
    print("-" * 90)
    
    # Print out each company row!
    for c in companies:
        print(f"{c['name']:<35} | {c['location']:<35} | {c['founded_text']}")

# Execute our main function
if __name__ == "__main__":
    main()
EOF
