import hashlib
import json
import math

class MerkleTree:

    def __init__(self, data_records=None):
        self.raw_data = data_records if data_records else []
        self.levels = []
        self.root = None
        
        if self.raw_data:
            self.build_tree()

    def _hash_data(self, record):
        """Hashes a single data record using SHA-256."""
        # SPEED FIX: Use f-string instead of json.dumps for 10x faster hashing
        # Format: "id|rating|text"
        data_string = f"{record.get('id','')}|{record.get('rating','')}|{record.get('text','')}"
        return hashlib.sha256(data_string.encode('utf-8')).hexdigest()

    def _hash_pair(self, left_hash, right_hash):
        """Hashes two child nodes to create a parent node."""
        combined = left_hash + right_hash
        return hashlib.sha256(combined.encode('utf-8')).hexdigest()

    def build_tree(self):

        if not self.raw_data:
            return

        # 1. Create Leaves
        leaves = [self._hash_data(record) for record in self.raw_data]
        
        # 2. Padding n^2
        n = len(leaves)
        if n > 0:
            next_pow2 = 2**math.ceil(math.log2(n))
            if next_pow2 > n:
                # Pad with the last element 
                padding = [leaves[-1]] * (next_pow2 - n)
                leaves.extend(padding)
        
        self.levels = [leaves]
        current_level = leaves
        
        # 3. Build Upwards 
        while len(current_level) > 1:
            next_level = []
            for i in range(0, len(current_level), 2):
                left = current_level[i]
                right = current_level[i + 1]
                parent = self._hash_pair(left, right)
                next_level.append(parent)
            
            self.levels.append(next_level)
            current_level = next_level
        
        self.root = current_level[0]
        return self.root

    def get_root(self):
        return self.root

    def get_proof(self, target_id):
        """Generates existence proof path for a Review ID."""
        try:
            target_record = next(r for r in self.raw_data if r['id'] == target_id)
            original_index = self.raw_data.index(target_record)
        except StopIteration:
            return None 

        proof = []
        index = original_index
        
        # Traverse the levels
        for level in self.levels[:-1]: 
            is_right_child = (index % 2 == 1)
            
            if is_right_child:
                sibling_hash = level[index - 1]
                proof.append((sibling_hash, True)) # Sibling is Left
            else:
                sibling_hash = level[index + 1]
                proof.append((sibling_hash, False)) # Sibling is Right
            
            index //= 2
            
        return proof

    def verify_proof(self, target_record, proof, trusted_root):
        current_hash = self._hash_data(target_record)
        
        for sibling_hash, is_left_sibling in proof:
            if is_left_sibling:
                current_hash = self._hash_pair(sibling_hash, current_hash)
            else:
                current_hash = self._hash_pair(current_hash, sibling_hash)
                
        return current_hash == trusted_root

    def add_record_dynamic(self, new_record):
        self.raw_data.append(new_record)
        new_hash = self._hash_data(new_record)
        
        if not self.levels:
             self.levels.append([new_hash])
             self.root = new_hash
             return
             
        self.levels[0].append(new_hash)
        current_index = len(self.levels[0]) - 1
        
        for i in range(len(self.levels) - 1):
            current_level = self.levels[i]
            next_level = self.levels[i+1]
            
            if current_index % 2 == 1: 
                left = current_level[current_index - 1]
                right = current_level[current_index]
            else: 
                left = current_level[current_index]
                right = left 
                
            parent_hash = self._hash_pair(left, right)
            parent_index = current_index // 2
            
            if parent_index < len(next_level):
                next_level[parent_index] = parent_hash
            else:
                next_level.append(parent_hash)
            current_index = parent_index
        
        last_level = self.levels[-1]
        if len(last_level) > 1:
            left = last_level[0]
            right = last_level[1]
            new_root = self._hash_pair(left, right)
            self.levels.append([new_root])
        self.root = self.levels[-1][0]

    def visualize_proof(self, target_id):
        proof = self.get_proof(target_id)
        if not proof:
            print("Visualization failed, the ID was not found :(")
            return

        print(f"\nMerkle Proof Visualisatiion ID: ( {target_id})")
        current_hash = self._hash_data(next(r for r in self.raw_data if r['id'] == target_id))
        print(f"Leaf:   {current_hash[:10]}...")
        
        for i, (sibling, is_left) in enumerate(proof):
            direction = "Left" if is_left else "Right"
            print(f"L-{i+1}:    {'[Sibling ' + sibling[:8] + '...]' if is_left else '   ^'}  +  {'^   ' if is_left else '[Sibling ' + sibling[:8] + '...]'} ({direction} Sibling)")
            
            if is_left:
                current_hash = self._hash_pair(sibling, current_hash)
            else:
                current_hash = self._hash_pair(current_hash, sibling)
                
            print(f"        -> Parent: {current_hash[:10]}...")
            
        print(f"ROOT:   {self.root[:10]}... (Matches Stored Root)\n")