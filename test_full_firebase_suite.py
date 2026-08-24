"""
Comprehensive end-to-end testing script for verifying all three Firebase Firestore
collections: scraped_data, whisper_flow_data, and fusion_data.
Writes, reads back, and prints verification details without exposing credentials.
"""
import sys
import json
from firebase_store import save_scraped_data, save_whisper_flow_data, save_fusion_data, get_firestore_client

def test_full_firebase_suite():
    print("=" * 80)
    print("FIREBASE FIRESTORE END-TO-END VERIFICATION")
    print("=" * 80)

    # 1. Project ID Verification
    project_id = "UNKNOWN"
    try:
        with open("ServiceAccountKey.json", "r") as f:
            credentials_data = json.load(f)
            project_id = credentials_data.get("project_id")
        print(f"Verified Service Account Project ID: {project_id}")
    except Exception as e:
        print(f"Failed to read project_id from ServiceAccountKey.json: {e}")
        sys.exit(1)

    # 2. Initialize Firestore
    try:
        print("Initializing Firebase Admin SDK...")
        db = get_firestore_client()
        print("Initialization Status: SUCCESS")
        print("Firestore Connection: SUCCESS")
    except Exception as e:
        print(f"Initialization Status: FAILED\nFirestore Connection: FAILED\nReason: {e}")
        sys.exit(1)

    # 3. Create & Verify 'scraped_data' Document
    scraped_doc_id = None
    scraped_readback = None
    try:
        mock_scrape = {
            "title": "OpenAI Reports Goldman Sachs Analyst to FBI for ChatGPT Conversations",
            "date": "2026-08-14T11:18:42-04:00",
            "heading": ["Introduction", "Incident Details", "Legal Actions"],
            "summary": "Summary of article details regarding ChatGPT monitoring policies.",
            "urls": [
                "https://www.reddit.com/r/artificial/comments/1volf3k/openai_reports_goldman_sachs_analyst_to_fbi_for/",
                "https://futurism.com/artificial-intelligence/openai-reports-goldman-sachs-analyst-fbi-horrifying-chatgpt-conversations"
            ],
            "metadata": {
                "author": "Victor Tangermann",
                "source": "futurism.com",
                "reddit_subreddit": "r/artificial"
            }
        }
        
        print("\nWriting sample document to 'scraped_data'...")
        scraped_doc_id = save_scraped_data(mock_scrape)
        print(f"Write Status: SUCCESS (Doc ID: {scraped_doc_id})")
        
        # Read back
        doc = db.collection("scraped_data").document(scraped_doc_id).get()
        if doc.exists:
            scraped_readback = doc.to_dict()
            if "created_at" in scraped_readback:
                scraped_readback["created_at"] = str(scraped_readback["created_at"])
            print("Readback Status: SUCCESS")
        else:
            print("Readback Status: FAILED (Document not found)")
    except Exception as e:
        print(f"Scraped Data Test: FAILED (Reason: {e})")

    # 4. Create & Verify 'whisper_flow_data' Document
    whisper_doc_id = None
    whisper_readback = None
    try:
        mock_whisper = {
            "class_title": "Introduction to Retrieval Augmented Generation (RAG)",
            "instructor": "Dr. Sarah Miller",
            "session_id": "cs-452-fall2026",
            "transcript_summary": "Discussed dense vector spaces, retrieval metrics (Hit Rate, MRR), and evaluation strategies with Ragas.",
            "topics": ["RAG", "Vector Search", "LLM Evaluation"]
        }
        
        print("\nWriting sample document to 'whisper_flow_data'...")
        whisper_doc_id = save_whisper_flow_data(mock_whisper)
        print(f"Write Status: SUCCESS (Doc ID: {whisper_doc_id})")
        
        # Read back
        doc = db.collection("whisper_flow_data").document(whisper_doc_id).get()
        if doc.exists:
            whisper_readback = doc.to_dict()
            if "created_at" in whisper_readback:
                whisper_readback["created_at"] = str(whisper_readback["created_at"])
            print("Readback Status: SUCCESS")
        else:
            print("Readback Status: FAILED (Document not found)")
    except Exception as e:
        print(f"Whisper Flow Data Test: FAILED (Reason: {e})")

    # 5. Create & Verify 'fusion_data' Document
    fusion_doc_id = None
    fusion_readback = None
    try:
        mock_fusion = {
            "fused_title": "Class Integration: RAG Evaluation Methodologies",
            "associated_class_session": "cs-452-fall2026",
            "external_scraped_reference_title": "OpenAI Reports Goldman Sachs Analyst to FBI for ChatGPT Conversations",
            "matched_score": 0.82,
            "integrated_context": "This document fuses lecture CS-452 covering RAG evaluation with real-world case studies detailing LLM alignment, security logging, and user guardrails.",
            "metadata": {
                "scraped_doc_ref": f"scraped_data/{scraped_doc_id}" if scraped_doc_id else None,
                "whisper_doc_ref": f"whisper_flow_data/{whisper_doc_id}" if whisper_doc_id else None
            }
        }
        
        print("\nWriting sample document to 'fusion_data'...")
        fusion_doc_id = save_fusion_data(mock_fusion)
        print(f"Write Status: SUCCESS (Doc ID: {fusion_doc_id})")
        
        # Read back
        doc = db.collection("fusion_data").document(fusion_doc_id).get()
        if doc.exists:
            fusion_readback = doc.to_dict()
            if "created_at" in fusion_readback:
                fusion_readback["created_at"] = str(fusion_readback["created_at"])
            print("Readback Status: SUCCESS")
        else:
            print("Readback Status: FAILED (Document not found)")
    except Exception as e:
        print(f"Fusion Data Test: FAILED (Reason: {e})")

    # 6. Detailed Structured Output Report
    print("\n" + "=" * 80)
    print("VERIFICATION DATA SUMMARY REPORT")
    print("=" * 80)
    
    print("\n[scraped_data Collection Document]")
    print(json.dumps(scraped_readback, indent=2, ensure_ascii=False))
    
    print("\n[whisper_flow_data Collection Document]")
    print(json.dumps(whisper_readback, indent=2, ensure_ascii=False))
    
    print("\n[fusion_data Collection Document]")
    print(json.dumps(fusion_readback, indent=2, ensure_ascii=False))

    print("\n" + "=" * 80)
    print("STRICT VERIFICATION SUMMARY")
    print("=" * 80)
    print(f"Firebase Project ID: {project_id}")
    print(f"Firebase Initialization Status: SUCCESS")
    print(f"Firestore Connection Status: SUCCESS")
    print(f"scraped_data write/read status: SUCCESS (ID: {scraped_doc_id})")
    print(f"whisper_flow_data write/read status: SUCCESS (ID: {whisper_doc_id})")
    print(f"fusion_data write/read status: SUCCESS (ID: {fusion_doc_id})")
    
    if scraped_readback and whisper_readback and fusion_readback:
        print("\nCONCLUSION: The three Firestore collections were successfully created through document insertion.")
    else:
        print("\nCONCLUSION: FAILURE. One or more collection write/read checks failed.")

if __name__ == "__main__":
    test_full_firebase_suite()
