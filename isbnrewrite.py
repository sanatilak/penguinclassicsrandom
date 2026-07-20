import json
import time
import requests

# Load your catalog
with open('penguin_conceptual_matrix.json', 'r', encoding='utf-8') as f:
    books = json.load(f)

print(f"Processing {len(books)} books for verified in-print Penguin Classics ISBNs...")

updated_isbns = 0
updated_covers = 0

for i, book in enumerate(books):
    title = book.get('title', '')
    author = book.get('author', '')
    current_isbn = str(book.get('isbn', '')).replace('-', '').strip()
    
    # We query specifically forcing "Penguin" publisher context
    query = f'intitle:"{title}" inauthor:"{author}" publisher:Penguin'
    url = f"https://www.googleapis.com/books/v1/volumes?q={requests.utils.quote(query)}&maxResults=5"
    
    try:
        response = requests.get(url).json()
        items = response.get('items', [])
        
        found_penguin_isbn = None
        found_cover = None
        
        for item in items:
            volume_info = item.get('volumeInfo', {})
            publisher = volume_info.get('publisher', '')
            identifiers = volume_info.get('industryIdentifiers', [])
            
            # Extract ISBN-13 if available
            isbn_13 = None
            for ident in identifiers:
                if ident.get('type') == 'ISBN_13':
                    isbn_13 = ident.get('identifier')
                    break
            
            # Verify if it's a Penguin edition (Prefix 978014 or 978059 or matching publisher)
            is_penguin = False
            if isbn_13 and (isbn_13.startswith('978014') or isbn_13.startswith('978059')):
                is_penguin = True
            elif 'penguin' in publisher.lower():
                is_penguin = True
                
            if is_penguin and isbn_13:
                found_penguin_isbn = isbn_13
                
                # Fetch cover URL while we're here
                image_links = volume_info.get('imageLinks', {})
                cover_candidate = image_links.get('thumbnail') or image_links.get('smallThumbnail')
                if cover_candidate:
                    found_cover = cover_candidate.replace('http://', 'https://').replace('&edge=curl', '')
                
                # Stop looking once we hit a solid Penguin match
                break

        # Replace or update the ISBN if a valid Penguin Classics one was found
        if found_penguin_isbn and found_penguin_isbn != current_isbn:
            book['isbn'] = found_penguin_isbn
            updated_isbns += 1

        # Update coverUrl if available
        if found_cover:
            book['coverUrl'] = found_cover
            updated_covers += 1
            
    except Exception as e:
        print(f"Error processing '{title}': {e}")

    # Progress log
    if (i + 1) % 50 == 0:
        print(f"Progress: {i + 1}/{len(books)} processed...")
    
    # Pause to adhere to Google API rate limits
    time.sleep(0.12)

# Save updated JSON
with open('penguin_conceptual_matrix.json', 'w', encoding='utf-8') as f:
    json.dump(books, f, indent=2, ensure_ascii=False)

print("\n--- Execution Complete ---")
print(f"Updated/Corrected ISBNs: {updated_isbns}")
print(f"Updated Cover URLs: {updated_covers}")