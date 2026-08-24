"""
Test script to verify Firebase Firestore initialization and document storage.
Uses a mock of Scrapling's structured output.
"""
import sys
import json
from firebase_store import save_scraped_data, get_firestore_client

def test_firebase():
    print("=" * 70)
    print("TESTING FIREBASE/FIRESTORE STORAGE LAYER")
    print("=" * 70)
    
    # 1. Test initialization
    try:
        print("Initializing Firestore client...")
        db = get_firestore_client()
        print("SUCCESS: Firebase initialized successfully using service account key.")
    except Exception as e:
        print(f"FAILED to initialize Firebase: {e}")
        sys.exit(1)

    # 2. Mock scraped data
    mock_data = {
        "title": "OpenAI Reports Goldman Sachs Analyst to FBI for ChatGPT Conversations",
        "date": "2026-08-14T11:18:42-04:00",
        "heading": [
            "Introduction",
            "Details of Incident",
            "Court Resolution"
        ],
        "summary": "This is a clean, noise-free summary of the article body describing the legal case involving Darren Zhou.",
        "urls": [
            "https://www.reddit.com/r/artificial/comments/1volf3k/openai_reports_goldman_sachs_analyst_to_fbi_for/",
            "https://futurism.com/artificial-intelligence/openai-reports-goldman-sachs-analyst-fbi-horrifying-chatgpt-conversations"
        ],
        "metadata": {
            "author": "Victor Tangermann",
            "source": "futurism.com",
            "reddit_subreddit": "r/artificial",
            "reddit_post_id": "t3_1volf3k",
            "reddit_score": "1009"
        }
    }

    # 3. Save to scraped_data
    try:
        print("\nAttempting to save mock scraped data to Firestore 'scraped_data' collection...")
        doc_id = save_scraped_data(mock_data)
        print(f"SUCCESS: Document successfully created in Firestore!")
        print(f"Document ID: {doc_id}")
        
        # Verify write by fetching the document back
        doc_ref = db.collection("scraped_data").document(doc_id)
        doc_snapshot = doc_ref.get()
        if doc_snapshot.exists:
            print("\nFetched Document back from Firestore for Verification:")
            written_data = doc_snapshot.to_dict()
            # Convert timestamp to string representation for printing
            if "created_at" in written_data:
                written_data["created_at"] = str(written_data["created_at"])
            print(json.dumps(written_data, indent=2, ensure_ascii=False))
        else:
            print("ERROR: Document could not be fetched back from collection.")
            
    except Exception as e:
        print(f"FAILED to write to Firestore: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_firebase()
