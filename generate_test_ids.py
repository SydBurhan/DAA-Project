import random
from data_loader_func import load_amazon_dataset, DATA_FILE_PATH

def generate_ids_file():
    print("--- GENERATING TEST IDs FILE ---")
    
    # Load a small subset to find valid IDs
    dataset = load_amazon_dataset(limit=10000)
    
    if not dataset:
        print("Error: Could not load dataset.")
        return

    # Pick 5 random valid IDs
    valid_ids = [dataset[i]['id'] for i in random.sample(range(len(dataset)), 5)]
    
    # Create fake IDs
    fake_ids = ["R99999_FAKE_ID_1", "INVALID_ID_TEST_2"]
    
    filename = "test_ids.txt"
    
    with open(filename, "w") as f:
        f.write("# --- VALID IDs (Copy these for 'Verify Existence') ---\n")
        for vid in valid_ids:
            f.write(f"{vid}\n")
        
        f.write("\n# --- FAKE IDs (Copy these to test 'Not Found') ---\n")
        for fid in fake_ids:
            f.write(f"{fid}\n")
            
    print(f"\nSuccessfully created '{filename}'")
    print("👉 Open this file to copy-paste IDs during your demo!")

if __name__ == "__main__":
    generate_ids_file()