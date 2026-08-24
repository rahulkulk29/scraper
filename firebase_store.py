import os
import datetime
import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore

_firestore_client = None

def get_firestore_client():
    """
    Initializes the Firebase Admin SDK using the local service account key if it has
    not been initialized already, and returns the Firestore client.
    """
    global _firestore_client
    if _firestore_client is not None:
        return _firestore_client

    # Define the service account path
    key_path = r"E:\linkedin\Scrapling\ServiceAccountKey.json"

    if not os.path.exists(key_path):
        raise FileNotFoundError(f"Firebase ServiceAccountKey.json not found at {key_path}")

    # Initialize app if not already initialized
    try:
        app = firebase_admin.get_app()
    except ValueError:
        # App is not initialized, initialize it now
        cred = credentials.Certificate(key_path)
        app = firebase_admin.initialize_app(cred)

    _firestore_client = firestore.client()
    return _firestore_client

def save_scraped_data(data):
    """
    Persists structured JSON data from a scrape into the 'scraped_data' collection.
    Standardized common JSON schema: { id, title, date, heading, summary, urls, source, metadata }
    """
    db = get_firestore_client()
    doc_ref = db.collection("scraped_data").document()
    
    doc_data = {
        "id": doc_ref.id,
        "title": data.get("title") or "",
        "date": data.get("date"),
        "heading": data.get("heading") or [],
        "summary": data.get("summary") or "",
        "urls": data.get("urls") or [],
        "source": data.get("metadata", {}).get("source") or data.get("source") or "",
        "metadata": {
            "author": data.get("metadata", {}).get("author"),
            "reddit_subreddit": data.get("metadata", {}).get("reddit_subreddit"),
            "reddit_post_id": data.get("metadata", {}).get("reddit_post_id"),
            "reddit_score": data.get("metadata", {}).get("reddit_score"),
            "reddit_comments": data.get("metadata", {}).get("reddit_comments"),
            "tags": data.get("metadata", {}).get("tags"),
            "category": data.get("metadata", {}).get("category"),
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
    }
    doc_ref.set(doc_data)
    return doc_ref.id

def save_whisper_flow_data(data):
    """
    Persists Wispr Flow class/meeting data into the 'whisper_flow_data' collection.
    Standardized common JSON schema: { id, title, date, heading, summary, urls, source, metadata }
    """
    db = get_firestore_client()
    doc_ref = db.collection("whisper_flow_data").document()
    
    doc_data = {
        "id": doc_ref.id,
        "title": data.get("class_title") or data.get("title") or "",
        "date": data.get("date"),
        "heading": data.get("topics") or data.get("heading") or [],
        "summary": data.get("transcript_summary") or data.get("summary") or "",
        "urls": data.get("urls") or [],
        "source": "wispr_flow",
        "metadata": {
            "session_id": data.get("session_id") or data.get("metadata", {}).get("session_id"),
            "instructor": data.get("instructor") or data.get("metadata", {}).get("instructor"),
            "topics": data.get("topics") or data.get("metadata", {}).get("topics") or [],
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
    }
    doc_ref.set(doc_data)
    return doc_ref.id

def save_fusion_data(data):
    """
    Persists fused class and scraped data into the 'fusion_data' collection.
    """
    db = get_firestore_client()
    doc_data = dict(data)
    doc_data["created_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    
    doc_ref = db.collection("fusion_data").document()
    doc_ref.set(doc_data)
    return doc_ref.id
