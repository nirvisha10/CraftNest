import hashlib

class Block:
    def __init__(self, index, data, previous_hash):
        self.index = index
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_data = str(self.index) + self.data + self.previous_hash
        return hashlib.sha256(block_data.encode()).hexdigest()


# Create Genesis Block
block1 = Block(1, "First Block", "0")

# Create second block
block2 = Block(2, "Second Block", block1.hash)

# Create third block
block3 = Block(3, "Third Block", block2.hash)


# Display blockchain
print("Block 1 Hash:", block1.hash)
print("Block 2 Hash:", block2.hash)
print("Block 3 Hash:", block3.hash)

# Demonstrate immutability
print("\n--- Changing Block 1 Data ---")
block1.data = "Changed Data"

print("New Block 1 Hash:", block1.calculate_hash())
print("Old Block 1 Hash:", block1.hash)

if block1.calculate_hash() != block1.hash:
    print("Block 1 is modified!")
    print("Immutability is demonstrated.")