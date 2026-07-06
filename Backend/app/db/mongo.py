from motor.motor_asyncio import AsyncIOMotorClient #AsyncIOMotorClient comes from Motor, which is the official asynchronous MongoDB driver for Python.It lets you interact with MongoDB using async/await, unlike PyMongo which is synchronous.
from app.core.config import get_settings

settings = get_settings()

mongo_client = None
use_mock = False

async def connect_mongo():
    global mongo_client, use_mock
    try:
        mongo_client = AsyncIOMotorClient(settings.MONGODB_URI, serverSelectionTimeoutMS=2000)
        # Verify connection immediately
        await mongo_client.admin.command('ping') #db  connection happens
        print(f"✅ Connected to MongoDB")
        use_mock = False
    except Exception as e:
        print(f"⚠️  MongoDB connection failed. Switching to Mock Database.")
        mongo_client = None
        use_mock = True

async def close_mongo():
    global mongo_client
    if mongo_client:
        mongo_client.close()
        print("Closed MongoDB connection")

# Mock Database for fallback when MongoDB is unavailable
class MockCollection:
    def __init__(self):
        self.data = {}

    async def find_one(self, query):
        """Find a document matching the query"""
        for item in self.data.values():
            if all(item.get(k) == v for k, v in query.items()):
                return item
        return None

    async def insert_one(self, document):
        """Insert a document and return result with inserted_id"""
        from bson import ObjectId
        doc_id = str(ObjectId())
        document["_id"] = doc_id
        self.data[doc_id] = document
        
        class InsertResult:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id
        return InsertResult(doc_id)

class MockDatabase:
    def __init__(self):
        self.users = MockCollection()

mock_db = MockDatabase()

async def get_database():
    global mongo_client, use_mock
    
    if use_mock:
        return mock_db
        
    if mongo_client is None:
        await connect_mongo()
        
    if use_mock:  # Check again after connect attempt
        return mock_db
        
    return mongo_client.rag_chatbot
