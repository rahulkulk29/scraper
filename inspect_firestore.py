"""
Inspection script to query and print existing collections and document structures in Firestore.
"""
from firebase_store import get_firestore_client

def inspect_db():
    print("=" * 80)
    print("FIRESTORE COLLECTIONS & DOCUMENTS INSPECTION")
    print("=" * 80)
    
    db = get_firestore_client()
    
    for collection_name in ["scraped_data", "whisper_flow_data", "fusion_data"]:
        print(f"\nCollection: {collection_name}")
        docs = list(db.collection(collection_name).limit(3).stream())
        print(f"Total retrieved sample docs: {len(docs)}")
        for doc in docs:
            print(f"  Document ID: {doc.id}")
            data = doc.to_dict()
            # Stringify datetime objects for printing
            for k, v in list(data.items()):
                if hasattr(v, 'isoformat'):
                    data[k] = str(v)
                elif isinstance(v, dict):
                    for dk, dv in list(v.items()):
                        if hasattr(dv, 'isoformat'):
                            v[dk] = str(dv)
            print(f"  Data: {data}")

if __name__ == "__main__":
    inspect_db()
