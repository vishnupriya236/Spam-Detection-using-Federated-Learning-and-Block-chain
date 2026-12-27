"""Simple educational SHA-256 proof-of-work blockchain."""
import hashlib
import json
from time import time


class Block:
    def __init__(self, index, weights_hash, previous_hash, timestamp=None, nonce=0):
        self.index = index
        self.weights_hash = weights_hash
        self.previous_hash = previous_hash
        self.timestamp = timestamp if timestamp is not None else time()
        self.nonce = nonce
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_data = {
            "index": self.index,
            "weights_hash": self.weights_hash,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
        }
        encoded = json.dumps(block_data, sort_keys=True).encode()
        return hashlib.sha256(encoded).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "weights_hash": self.weights_hash,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
            "hash": self.hash,
        }


class Blockchain:
    def __init__(self, db_collection=None, difficulty=2):
        self.chain = []
        self.db_collection = db_collection
        self.difficulty = difficulty
        if self.db_collection is not None:
            try:
                stored = list(self.db_collection.find({}, {"_id": 0}).sort("index", 1))
                if stored:
                    self.chain = [
                        Block(
                            item["index"], item["weights_hash"], item["previous_hash"],
                            item.get("timestamp"), item.get("nonce", 0)
                        )
                        for item in stored
                    ]
                    for block, item in zip(self.chain, stored):
                        block.hash = item.get("hash", block.calculate_hash())
            except Exception as exc:
                print(f"Could not load blockchain from MongoDB: {exc}")
        if not self.chain:
            self.create_genesis_block()

    def create_genesis_block(self):
        genesis = Block(0, "GENESIS", "0")
        self._mine(genesis)
        self.chain.append(genesis)
        self._save(genesis)
        return genesis

    def _mine(self, block):
        prefix = "0" * self.difficulty
        while not block.hash.startswith(prefix):
            block.nonce += 1
            block.hash = block.calculate_hash()

    def _save(self, block):
        if self.db_collection is not None:
            try:
                self.db_collection.update_one(
                    {"index": block.index}, {"$set": block.to_dict()}, upsert=True
                )
            except Exception as exc:
                print(f"Could not save blockchain block: {exc}")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, weights_hash):
        previous = self.get_latest_block()
        block = Block(len(self.chain), weights_hash, previous.hash)
        self._mine(block)
        self.chain.append(block)
        self._save(block)
        return block

    def is_chain_valid(self):
        prefix = "0" * self.difficulty
        for index, block in enumerate(self.chain):
            if block.hash != block.calculate_hash() or not block.hash.startswith(prefix):
                return False
            if index > 0 and block.previous_hash != self.chain[index - 1].hash:
                return False
        return True
