import json
from collections import Counter

# Expanded maps with broad structural patterns to minimize "Literary Fiction" spillover
SUBGENRE_MAPS = {
    "Mystery & Detective": {
        "authors": ["doyle", "collins", "leblanc", "chesterton", "vidocq", "gaboriau", "poe", "christie"],
        "keywords": ["sherlock", "holmes", "carbuncle", "sign of four", "hound of the", "armadale", "moonstone", "woman in white", "lupin", "gentleman-thief", "mystery", "clue", "detective", "murder", "crime", "inspector", "assassination"]
    },
    "Drama: Tragedy": {
        "authors": ["shakespeare", "marlowe", "sophocles", "euripides", "racine", "corneille", "webster", "middleton", "eschylus", "seneca", "ibsen", "chekhov"],
        "keywords": ["tragedy", "macbeth", "hamlet", "king lear", "othello", "bacchae", "play", "crucible", "salesman", "plays", "oedipus", "antigone", "oresteia", "medea", "hedda gabler"]
    },
    "Drama: Comedy": {
        "authors": ["aristophanes", "terence", "plautus", "goldoni", "moliere", "wilde", "sheridan", "gogol", "shaw"],
        "keywords": ["comedy", "comedies", "earnest", "birds", "knights", "barber of seville", "misanthrope", "tartuffe", "pygmalion", "importance of being"]
    },
    "Poetry": {
        "authors": ["homer", "virgil", "ovid", "dante", "blake", "keats", "coleridge", "milton", "byron", "rossetti", "rimbaud", "baudelaire", "whitman", "dickinson", "wordsworth", "shelley", "puskin", "horace", "lucretius"],
        "keywords": ["poems", "poetry", "odes", "epodes", "sonnets", "verse", "epic", "odyssey", "iliad", "aeneid", "divine comedy", "inferno", "purgatorio", "paradiso", "selected poems", "anthology of", "leaves of grass", "ballads", "canto"]
    },
    "Philosophy": {
        "authors": ["plato", "aristotle", "nietzsche", "descartes", "hume", "boethius", "confucius", "mozi", "marx", "kropotkin", "kant", "schopenhauer", "epicurus", "machiavelli", "rousseau", "locke", "hobbes", "spinoza", "hegel", "lao tzu", "zhuangzi"],
        "keywords": ["philosophy", "ethics", "republic", "discourse", "meditations", "critique", "treatise", "analects", "antichrist", "beyond good and evil", "tao", "symposium", "zarathustra", "prince", "leviathan", "social contract", "utopia"]
    },
    "Autobiography/Memoir": {
        "authors": ["franklin", "darwin", "casanova", "rousseau", "st augustine", "pepys", "murasaki", "cellini", "equiano", "de quincey"],
        "keywords": ["autobiography", "memoir", "diary", "diaries", "confessions", "journal", "life of", "narrative of", "reminiscent", "letters to", "personal narrative"]
    },
    "Essays": {
        "authors": ["montaigne", "bacon", "emerson", "hazlitt", "proust", "orwell", "seneca", "plutarch"],
        "keywords": ["essays", "aphorisms", "papers", "reflections", "selected essays", "fables", "meditations on"]
    },
    "Gothic/Horror": {
        "authors": ["stoker", "shelley", "lovecraft", "poe", "le fanu", "radcliffe", "blackwood", "hoffmann", "lewis"],
        "keywords": ["dracula", "frankenstein", "cthulhu", "gothic", "horror", "weird stories", "ghost", "vampire", "witch house", "otranto", "monk", "turn of the screw", "jekyll", "hyde"]
    },
    "Romance": {
        "authors": ["austen", "brontë", "chopin", "stendhal", "flaubert", "sand"],
        "keywords": ["pride and prejudice", "sense and sensibility", "emma", "wuthering heights", "jane eyre", "romance", "love stories", "affair", "madame bovary", "persuasion", "mansfield park"]
    },
    "Science Fiction & Dystopian": {
        "authors": ["orwell", "wells", "huxley", "zamyatin", "verne"],
        "keywords": ["1984", "animal farm", "time machine", "invisible man", "war of the worlds", "dystopian", "utopia", "first men in the moon", "nautilus", "twenty thousand leagues", "journey to the center"]
    },
    "Historical Fiction": {
        "authors": ["scott", "dumas", "manzoni", "cooper", "tolstoy", "hugo"],
        "keywords": ["two cities", "historical", "chronicle", "waverley", "ivanhoe", "three musketeers", "monte cristo", "war and peace", "les misérables", "hunchback", "last of the mohicans"]
    }
}

def identify_subgenre(title, author, main_genre):
    title_lower = title.lower()
    author_lower = author.lower()
    
    # 1. Direct matches based on explicit configuration footprints
    for subgenre, criteria in SUBGENRE_MAPS.items():
        if any(auth in author_lower for auth in criteria["authors"]):
            return subgenre
        if any(kw in title_lower for kw in criteria["keywords"]):
            return subgenre
            
    # 2. Structural pattern matching for non-fiction variants
    if main_genre.lower() == "classic nonfiction" or "nonfiction" in main_genre.lower():
        if any(w in title_lower for w in ["history", "campaigns", "annals", "lives", "war", "conquest", "decline", "fall"]):
            return "History & Politics"
        return "Literary Nonfiction"
        
    # 3. Dynamic Title-based fallback hints to rescue items before standard "Literary Fiction"
    if any(w in title_lower for w in ["story of", "tales", "adventures of", "journey", "expedition"]):
        return "Historical Fiction" # Classics with journeys are typically historical epics/travelogues
        
    return "Literary Fiction"

def process_catalog(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        books = json.load(f)
        
    subgenre_counts = Counter()
        
    for book in books:
        title = book.get("title", "")
        author = book.get("author", "")
        main_genre = book.get("genre", "Classic Fiction")
        
        assigned_subgenre = identify_subgenre(title, author, main_genre)
        book["subgenre"] = assigned_subgenre
        subgenre_counts[assigned_subgenre] += 1
        
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(books, f, indent=2, ensure_ascii=False)
        
    print(f"✨ Tagging Complete! Saved fully categorized catalog to '{output_path}'.\n")
    print("📊 Subgenre Allocation Breakdown:")
    print("-" * 40)
    for subgenre, count in subgenre_counts.most_common():
        print(f"  • {subgenre:<28}: {count} books")

if __name__ == "__main__":
    process_catalog("penguin_classics_catalog.json", "penguin_classics_subgenres.json")