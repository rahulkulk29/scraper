"""
End-to-end quality validation test. 
1. Re-populates Firestore collections using the strict common schema.
2. Runs the fusion pipeline checking relevant and irrelevant matches.
"""
import sys
import json
from firebase_store import save_scraped_data, save_whisper_flow_data, get_firestore_client
from fusion_code.normalization import normalize_document
from fusion_code.fusion import calculate_relevance, fuse_records

def run_e2e_schema_validation():
    print("=" * 80)
    print("RUNNING E2E SCHEMA & MATCHING QUALITY TEST")
    print("=" * 80)
    
    # 1. Mock inputs exactly representing the real Scrapling output
    scraped_relevant = {
      "title": "OpenAI Reports Goldman Sachs Analyst to FBI for Horrifying ChatGPT Conversations",
      "date": "2026-08-14T11:18:42-04:00",
      "heading": [],
      "summary": "This article discusses OpenAI's ChatGPT user metrics and LLM monitoring policy.",
      "urls": ["https://www.reddit.com/r/artificial/comments/1volf3k/openai_reports_goldman_sachs_analyst_to_fbi_for/", "https://futurism.com/artificial-intelligence/openai-reports-goldman-sachs-analyst-fbi-horrifying-chatgpt-conversations"],
      "metadata": {
        "author": "Victor Tangermann",
        "source": "futurism.com",
        "reddit_subreddit": "r/artificial"
      }
    }

    scraped_irrelevant = {
      "title": "Sainsbury's pauses AI facial recognition after wrongful shoplifting accusation",
      "date": "2026-08-19T00:00:00Z",
      "heading": ["Accusation", "Store Policy"],
      "summary": "This document covers grocery retail security systems and local camera monitoring algorithms.",
      "urls": ["https://www.linkedin.com/news/story/sainsburys-store-pauses-ai-scan-7515420/"],
      "metadata": {
        "author": "News Team",
        "source": "linkedin.com",
        "reddit_subreddit": "r/artificial"
      }
    }

    # Wispr Flow class transcript summary (focuses on ChatGPT / LLM Security / OpenAI)
    class_data = {
      "class_title": "Ethics in LLM Applications and ChatGPT Guardrails",
      "date": "2026-08-24T12:00:00Z",
      "topics": ["ChatGPT", "LLM", "OpenAI", "Security"],
      "transcript_summary": "Discussed user threats, policy violations, and how OpenAI monitors conversations.",
      "instructor": "Dr. Sarah Miller",
      "session_id": "cs-490-fall2026"
    }

    # 2. Write to Firestore using updated schema-strict functions
    print("\nWriting test documents to Firestore...")
    s_rel_id = save_scraped_data(scraped_relevant)
    s_irrel_id = save_scraped_data(scraped_irrelevant)
    w_id = save_whisper_flow_data(class_data)
    
    print(f"Written Scraped Relevant ID: {s_rel_id}")
    print(f"Written Scraped Irrelevant ID: {s_irrel_id}")
    print(f"Written Whisper Class ID: {w_id}")

    # 3. Read back and verify exact top-level schema identity
    db = get_firestore_client()
    
    w_doc = db.collection("whisper_flow_data").document(w_id).get().to_dict()
    s_rel_doc = db.collection("scraped_data").document(s_rel_id).get().to_dict()
    s_irrel_doc = db.collection("scraped_data").document(s_irrel_id).get().to_dict()

    norm_w = normalize_document(w_doc)
    norm_s_rel = normalize_document(s_rel_doc)
    norm_s_irrel = normalize_document(s_irrel_doc)

    print("\n" + "=" * 80)
    print("TOP-LEVEL SCHEMA DESERIALIZATION COMPARISON")
    print("=" * 80)
    print("Wispr Flow Normalized Schema keys:", list(norm_w.keys()))
    print("Scraped Data Normalized Schema keys:", list(norm_s_rel.keys()))
    
    schemas_identical = (list(norm_w.keys()) == list(norm_s_rel.keys()))
    print(f"Top-Level Schemas Identical: {'YES' if schemas_identical else 'NO'}")

    # 4. Perform relevance testing
    print("\n" + "=" * 80)
    print("RELEVANCE & FUSION QUALITY TESTING")
    print("=" * 80)
    
    threshold = 0.4
    
    # CASE A: Match relevant
    score_rel, matched_rel = calculate_relevance(norm_s_rel, norm_w)
    print(f"Case A (Relevant Scraped): Score={score_rel:.2f}, Matched={matched_rel}")
    is_rel_match = score_rel >= threshold
    print(f"Decision: {'ACCEPTED' if is_rel_match else 'REJECTED'}")
    
    if is_rel_match:
        fused = fuse_records(norm_s_rel, norm_w, score_rel, matched_rel)
        fusion_ref = db.collection("fusion_data").document()
        fusion_ref.set(fused)
        print(f"Successfully wrote fusion record {fusion_ref.id} to Firestore.")
        
        # Read back verification
        retrieved = fusion_ref.get().to_dict()
        if retrieved:
            print("Fusion document read back validation: SUCCESS")
            print("Fusion payload:\n", json.dumps(retrieved, indent=2, ensure_ascii=False))

    # CASE B: Match irrelevant
    score_irrel, matched_irrel = calculate_relevance(norm_s_irrel, norm_w)
    print(f"\nCase B (Irrelevant Scraped): Score={score_irrel:.2f}, Matched={matched_irrel}")
    is_irrel_match = score_irrel >= threshold
    print(f"Decision: {'ACCEPTED' if is_irrel_match else 'REJECTED'}")
    
    # Output execution check
    print("\n" + "=" * 80)
    print("TEST SUITE RESULTS")
    print("=" * 80)
    print(f"Top-level schema match: {'YES' if schemas_identical else 'NO'}")
    print(f"Relevant case match accepted: {'YES' if is_rel_match else 'NO'}")
    print(f"Irrelevant case match rejected: {'YES' if not is_irrel_match else 'NO'}")

if __name__ == "__main__":
    run_e2e_schema_validation()
