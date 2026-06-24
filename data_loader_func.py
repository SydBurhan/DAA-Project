import json
import gzip
from typing import List, Dict

# --- CONFIGURATION (Set by main script) ---
# NOTE: This path MUST be updated in the main runner script (main_cli_runner.py)
# to match your downloaded file location.
DATA_FILE_PATH = 'Electronics_5.json.gz' 

def load_amazon_dataset(limit=1000000) -> List[Dict]:
   
    print(f"Loading {limit} records from {DATA_FILE_PATH}...")
    data = []
    
    # Check for Compression
    opener = gzip.open if DATA_FILE_PATH.endswith('.gz') else open
    
    try:
        # Use 'rt' (read text) mode with encoding='utf-8'
        with opener(DATA_FILE_PATH, 'rt', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if i >= limit:
                    break
                try:
                    record = json.loads(line)
                    # Normalize Data Fields
                    clean_rec = {
                        # Create unique ID using reviewerID, asin, and index (ensures uniqueness)
                        'id': f"{record.get('reviewerID', 'unk')}_{record.get('asin', 'unk')}_{i}",
                        'text': record.get('reviewText', ''),
                        'rating': record.get('overall', 0)
                    }
                    data.append(clean_rec)
                except json.JSONDecodeError:
                    continue
                    
    except FileNotFoundError:
        print(f"Error: File not found at {DATA_FILE_PATH}")
        print("Please check that the file is in the same directory as this script.")
        return []
        
    print(f"Successfully loaded {len(data)} records.")
    return data