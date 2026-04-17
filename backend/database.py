"""Database module with MongoDB and JSON file fallback."""

import os
import json
import uuid
from datetime import datetime
from config import MONGODB_URL, DATABASE_NAME

# Try MongoDB first
MONGO_AVAILABLE = False
client = None
db = None

try:
    from motor.motor_asyncio import AsyncIOMotorClient
    MONGO_AVAILABLE = True
except ImportError:
    MONGO_AVAILABLE = False


# ─── JSON File-based Fallback Database ───

class JsonCollection:
    """Simulates a MongoDB collection using JSON files."""

    def __init__(self, name, base_dir="data"):
        self.name = name
        self.base_dir = base_dir
        self.file_path = os.path.join(base_dir, f"{name}.json")
        os.makedirs(base_dir, exist_ok=True)
        if not os.path.exists(self.file_path):
            self._save([])

    def _load(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save(self, data):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    async def insert_one(self, doc):
        data = self._load()
        doc_id = str(uuid.uuid4().hex[:24])
        doc["_id"] = doc_id
        data.append(doc)
        self._save(data)

        class Result:
            def __init__(self, id):
                self.inserted_id = id
        return Result(doc_id)

    async def find_one(self, query=None, sort=None):
        data = self._load()
        results = self._filter(data, query)
        if sort:
            for key, direction in reversed(sort) if isinstance(sort, list) else [sort]:
                results.sort(key=lambda x: x.get(key, ""), reverse=(direction == -1))
        return results[0] if results else None

    def find(self, query=None):
        return JsonCursor(self._load(), query)

    def _filter(self, data, query):
        if not query:
            return data
        results = []
        for doc in data:
            match = True
            for key, value in query.items():
                doc_val = doc.get(key)
                if isinstance(value, dict) and "$oid" in str(value):
                    continue
                if doc_val != value and str(doc_val) != str(value):
                    match = False
                    break
            if match:
                results.append(doc)
        return results

    async def count_documents(self, query=None):
        data = self._load()
        return len(self._filter(data, query))

    async def delete_one(self, query):
        data = self._load()
        filtered = self._filter(data, query)
        if filtered:
            data.remove(filtered[0])
            self._save(data)

    async def delete_many(self, query=None):
        if not query:
            self._save([])
        else:
            data = self._load()
            to_remove = self._filter(data, query)
            for item in to_remove:
                data.remove(item)
            self._save(data)

    async def create_index(self, *args, **kwargs):
        pass  # No-op for JSON storage


class JsonCursor:
    """Simulates a MongoDB cursor for async iteration."""

    def __init__(self, data, query=None):
        self.data = data
        self.query = query
        self._sorted = False
        self._sort_key = None
        self._sort_dir = 1
        self._filtered = None

    def sort(self, key, direction=-1):
        self._sort_key = key
        self._sort_dir = direction
        return self

    def _get_results(self):
        if self._filtered is None:
            if self.query:
                results = []
                for doc in self.data:
                    match = True
                    for k, v in self.query.items():
                        if doc.get(k) != v and str(doc.get(k)) != str(v):
                            match = False
                            break
                    if match:
                        results.append(doc)
                self._filtered = results
            else:
                self._filtered = self.data

        if self._sort_key:
            self._filtered.sort(
                key=lambda x: x.get(self._sort_key, ""),
                reverse=(self._sort_dir == -1)
            )

        return self._filtered

    def __aiter__(self):
        self._results = iter(self._get_results())
        return self

    async def __anext__(self):
        try:
            return next(self._results)
        except StopIteration:
            raise StopAsyncIteration


class JsonDB:
    """Simulates a MongoDB database using JSON files."""

    def __init__(self, base_dir="data"):
        self.base_dir = base_dir
        self._collections = {}

    def __getattr__(self, name):
        if name.startswith("_") or name == "base_dir":
            return super().__getattribute__(name)
        if name not in self._collections:
            self._collections[name] = JsonCollection(name, self.base_dir)
        return self._collections[name]


# ─── Connection Functions ───

async def connect_db():
    """Initialize database connection."""
    global client, db, MONGO_AVAILABLE

    if MONGO_AVAILABLE:
        try:
            client = AsyncIOMotorClient(MONGODB_URL, serverSelectionTimeoutMS=3000)
            # Test connection
            await client.server_info()
            db = client[DATABASE_NAME]
            await db.users.create_index("email", unique=True)
            await db.reports.create_index("user_id")
            print(f"[OK] Connected to MongoDB: {DATABASE_NAME}")
            return db
        except Exception as e:
            print(f"[WARN] MongoDB not available ({e}), using JSON file storage")
            MONGO_AVAILABLE = False

    # Fallback to JSON
    db = JsonDB(base_dir=os.path.join(os.path.dirname(__file__), "data"))
    print("[OK] Using JSON file database (data/ directory)")
    return db


async def close_db():
    """Close database connection."""
    global client
    if client and MONGO_AVAILABLE:
        client.close()
        print("[INFO] MongoDB connection closed")


def get_db():
    """Get database instance."""
    return db
