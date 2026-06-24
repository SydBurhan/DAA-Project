import copy
import sys
import random
import time
import tracemalloc
import statistics


try:
    from merkle_tree_class import MerkleTree
    from data_loader_func import load_amazon_dataset, DATA_FILE_PATH
except ImportError as e:
    print(f"Path did not load correctly :( {e}")
    sys.exit(1)

data_file_path_override = DATA_FILE_PATH 
TARGET_RECORD_COUNT = 1000000 #1 million

print("Initializing System... (Loading Data)", flush=True)

# Load data at startup
dataset = load_amazon_dataset(limit=TARGET_RECORD_COUNT)

if dataset:
    ORIGINAL_DATA_COPY = copy.deepcopy(dataset)
else:
    ORIGINAL_DATA_COPY = []
    print("Critical Error: Data load failed. Exiting.", flush=True)
    sys.exit(1)

DATASET = copy.deepcopy(ORIGINAL_DATA_COPY)
MERKLE_TREE = None
STORED_ROOT = None


class InteractiveCLI:

    
    def display_menu(self):
        print("\n" + "_"*50)
        print("|   Welcome to the CLI of Merkle Tree. How would you like to proceed?")
        print("="*50)
        print(f" Success!!: {len(DATASET)} Records Loaded :)")
        print(f"The Root has:   {'Built' if MERKLE_TREE and MERKLE_TREE.root else 'Not Built'}")
        print("\nMenu-")
        print("1.Build Tree & Save Root")
        print("2.Verify Existence")
        print("3.Dynamic Update")
        print("4.ATTACK: Manually Tamper Data")
        print("5.DEFENSE:Run Integrity Check")
        print("6.Run Performance Suite")
        print("7.Show Proof Path")
        print("8.Benchmark Proof Latency (<100ms Check)")
        print("0.Exit")
        return input("\nSelect an option (0-8): ")
    
    def handle_build_tree(self):
        global MERKLE_TREE, STORED_ROOT, DATASET
        DATASET = copy.deepcopy(ORIGINAL_DATA_COPY)
        if not DATASET: return

        print("Starting to build the Merkle Tree...", flush=True)
        tracemalloc.start()
        start = time.time()
        MERKLE_TREE = MerkleTree(DATASET)
        STORED_ROOT = MERKLE_TREE.get_root()
        end = time.time()
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        print(f"The Tree was built in {end - start:.4f} seconds.")
        print(f" The stored root is: {STORED_ROOT}")
        print(f" Memory usage: {peak / 1024**2:.2f} MB")

    def handle_verify_existence(self):
        if not MERKLE_TREE: return print("Build the Merkle Tree first -.-.")
        review_id = input("Enter ID to verify existence: ").strip()
        target = next((r for r in DATASET if r['id'] == review_id), None)
        if not target: return print("ID not found :(")
        
        proof = MERKLE_TREE.get_proof(review_id)
        valid = MERKLE_TREE.verify_proof(target, proof, STORED_ROOT)
        print(f"ID verified :D {valid}")

    def handle_tamper_data(self):
        if not DATASET: return
        idx = random.randint(0, len(DATASET)-1)
        print(f"Record is being modified #{idx}...")
        DATASET[idx]['text'] += " [Altered]"
        print(f"Data corrupted for ID {DATASET[idx]['id']}")

    def handle_integrity_check(self):
        if not STORED_ROOT: return print("Build the Merkle Tree first -.-")
        print("Tree is being rebuilt...", flush=True)
        new_tree = MerkleTree(DATASET)
        if new_tree.get_root() != STORED_ROOT:
            print("Data integrity violated :O")
        else:
            print("Data integrity verified ;) ")

    def handle_dynamic_update(self):
        if not MERKLE_TREE: return print("Build the Merkle Tree first -.-")
        rec = {'id': f'DYN_{time.time()}', 'text': 'Fast Update', 'rating': 5}
        t0 = time.time()
        MERKLE_TREE.add_record_dynamic(rec)
        print(f"Updated in {(time.time()-t0)*1000:.4f} ms.")

    def handle_visualization(self):
        if not MERKLE_TREE: return print("Build the Merkle Tree first -.-")
        review_id = input("Enter ID to visualize the path :@ ").strip()
        MERKLE_TREE.visualize_proof(review_id)

    def handle_proof_benchmark(self):
        if not MERKLE_TREE: return print("Build the Merkle Tree first -.-")
        
        print("\n--- PROOF LATENCY BENCHMARK ---")
        print("Testing 100 random IDs (Averaging results)...")
        
        bench_data = copy.deepcopy(ORIGINAL_DATA_COPY)
        latencies = []
        test_ids = [bench_data[i]['id'] for i in random.sample(range(len(bench_data)), 100)]
        
        # WARM UP (Crucial for consistent timing)
        print("Warming up JIT...", end="", flush=True)
        for _ in range(10):
            _ = MERKLE_TREE.get_proof(test_ids[0])
        print(" Done.")

        # Actual Benchmark
        for tid in test_ids:
            target = next(r for r in bench_data if r['id'] == tid)
            
            # Start timer precisely around the proof logic
            t0 = time.perf_counter() # perf_counter is more precise than time.time()
            proof = MERKLE_TREE.get_proof(tid)
            MERKLE_TREE.verify_proof(target, proof, STORED_ROOT)
            t1 = time.perf_counter()
            
            latencies.append(t1 - t0)
            
        avg_lat_ms = statistics.mean(latencies) * 1000
        min_lat_ms = min(latencies) * 1000
        max_lat_ms = max(latencies) * 1000
        
        print(f"Results (100 samples):")
        print(f"  Avg Latency: {avg_lat_ms:.4f} ms")
        print(f"  Min Latency: {min_lat_ms:.4f} ms")
        print(f"  Max Latency: {max_lat_ms:.4f} ms")
        
        if avg_lat_ms < 100:
            print(f"PASSED: {avg_lat_ms:.4f} ms < 100 ms requirement.")
        else:
            print(f"FAILED: {avg_lat_ms:.4f} ms > 100 ms requirement.")

    def handle_performance_suite(self):
        print("Measuring Performance", flush=True)
        bench_data = copy.deepcopy(ORIGINAL_DATA_COPY)
        if not bench_data: return print("Error: No data.")

        metrics = {}

        # --- 1. Throughput Table ---
        print("\n[1/4] Benchmarking Build Throughput...")
        dataset_sizes = [1000, 10000, 100000, 1000000]
        print(f"{'Size':<15} | {'Time (s)':<12} | {'Throughput (reviews/sec)':<25}")
        print("-" * 60)
        
        for size in dataset_sizes:
            if size > len(bench_data): continue
            subset = bench_data[:size]
            t_start = time.time()
            _ = MerkleTree(subset)
            t_end = time.time()
            duration = t_end - t_start
            rate = size / duration if duration > 0 else 0
            print(f"{size:,.0f} reviews:    {duration:.4f}s ({rate:,.0f} reviews/sec)")

        # --- 2. Memory Usage ---
        print("\n[2/4] Benchmarking Memory (Full Dataset)...")
        tracemalloc.start()
        full_tree = MerkleTree(bench_data)
        bench_root = full_tree.get_root()
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        print(f"Peak Memory: {peak_mem / 1024**2:.2f} MB")

        # --- 3. Proof Latency ---
        print("\n[3/4] Benchmarking Proof Latency (100 samples)...")
        latencies = []
        test_ids = [bench_data[i]['id'] for i in random.sample(range(len(bench_data)), 100)]
        
        # Warmup
        for _ in range(5): full_tree.get_proof(test_ids[0])

        for tid in test_ids:
            target = next(r for r in bench_data if r['id'] == tid)
            t0 = time.perf_counter()
            proof = full_tree.get_proof(tid)
            full_tree.verify_proof(target, proof, bench_root)
            latencies.append(time.perf_counter() - t0)
        
        avg_lat = statistics.mean(latencies) * 1000
        print(f"Proof Generation Time: {avg_lat:.4f} ms")
        if avg_lat < 100: print("Requirement Met: Proof Time < 100ms")

        # --- 4. Security Checks ---
        print("\n[4/4] Verifying Security...")
        tampered_data = copy.deepcopy(bench_data)
        tampered_data[0]['text'] += " [MODIFIED]"
        t_tree = MerkleTree(tampered_data)
        if t_tree.get_root() != bench_root: print("Requirement Met: Tamper Detected")
        
        rebuild_tree = MerkleTree(bench_data)
        if rebuild_tree.get_root() == bench_root: print("Requirement Met: Root Consistent")

    def run(self):
        while True:
            try:
                c = self.display_menu()
                if c=='1': self.handle_build_tree()
                elif c=='2': self.handle_verify_existence()
                elif c=='3': self.handle_dynamic_update()
                elif c=='4': self.handle_tamper_data()
                elif c=='5': self.handle_integrity_check()
                elif c=='6': self.handle_performance_suite()
                elif c=='7': self.handle_visualization()
                elif c=='8': self.handle_proof_benchmark()
                elif c=='0': break
            except KeyboardInterrupt:
                break

if __name__ == '__main__':
    InteractiveCLI().run()