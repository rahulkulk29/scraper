"""
Fuses normalized scraped_data and whisper_flow_data documents based on strict matching metrics
and writes the integration output to the fusion_data collection.
"""
import re
import datetime
import json
from fusion_code.normalization import normalize_document
from firebase_store import get_firestore_client

# Generic non-meaningful terms to exclude during overlap logic
GENERIC_EXCLUSIONS = {
    "and", "the", "with", "this", "that", "from", "for", "your", "data", "system",
    "using", "course", "class", "session", "lecture", "study", "analysis", "content",
    "report", "article", "post", "reddit", "reddit_subreddit", "about", "introduced",
    "concept", "concepts", "overview", "introduction", "basics"
}

def calculate_relevance(norm_scraped, norm_whisper):
    """
    Computes a strict, weighted topic match score between the scraped article and class data.
    Excludes generic terms and applies higher weights for matching titles and subheadings.
    """
    matched_concepts = []
    total_weight = 0.0

    # Tokenize and clean text fields
    def get_tokens(text):
        if not text:
            return set()
        words = re.findall(r"\b[a-zA-Z]{3,15}\b", text.lower())
        return {w for w in words if w not in GENERIC_EXCLUSIONS}

    scraped_title_tokens = get_tokens(norm_scraped["title"])
    scraped_body_tokens = get_tokens(norm_scraped["summary"])
    scraped_heading_tokens = set()
    for h in norm_scraped["heading"]:
        scraped_heading_tokens.update(get_tokens(h))

    whisper_title_tokens = get_tokens(norm_whisper["title"])
    whisper_body_tokens = get_tokens(norm_whisper["summary"])
    whisper_topic_tokens = set()
    for h in norm_whisper["heading"]:
        whisper_topic_tokens.update(get_tokens(h))

    # Weighting Calculations:
    # 1. Match between Class Title / Topics and Scraped Title (Weight: 0.5)
    title_matches = (whisper_title_tokens | whisper_topic_tokens) & scraped_title_tokens
    if title_matches:
        total_weight += 0.5 * len(title_matches)
        matched_concepts.extend(list(title_matches))

    # 2. Match between Class Title / Topics and Scraped Headings (Weight: 0.3)
    heading_matches = (whisper_title_tokens | whisper_topic_tokens) & scraped_heading_tokens
    if heading_matches:
        total_weight += 0.3 * len(heading_matches)
        matched_concepts.extend(list(heading_matches))

    # 3. Match between Class Body / Topics and Scraped Body Summary (Weight: 0.1)
    body_matches = (whisper_body_tokens | whisper_topic_tokens) & scraped_body_tokens
    if body_matches:
        total_weight += 0.1 * len(body_matches)
        matched_concepts.extend(list(body_matches))

    # Deduplicate matched concepts
    matched_concepts = list(set(matched_concepts))
    
    # Cap score at 1.0
    final_score = min(total_weight, 1.0)
    return final_score, matched_concepts

def fuse_records(norm_scraped, norm_whisper, score, matched_concepts):
    """
    Combines the information from both sources into a unified structure.
    """
    integrated_context = (
        f"This integration fuses Wispr Flow session '{norm_whisper['metadata'].get('session_id')}' "
        f"('{norm_whisper['title']}') with reference article '{norm_scraped['title']}' from source '{norm_scraped['source']}'.\n\n"
        f"Relevance overlap score: {score:.2f}\n"
        f"Fused Concepts: {', '.join(matched_concepts)}\n\n"
        f"Class Summary:\n{norm_whisper['summary']}\n\n"
        f"Reference Content Summary:\n{norm_scraped['summary']}"
    )
    
    return {
        "fused_title": f"Fused Integration: {norm_whisper['title']} & {norm_scraped['title']}",
        "associated_class_session": norm_whisper["metadata"].get("session_id"),
        "external_scraped_reference_title": norm_scraped["title"],
        "matched_score": score,
        "integrated_context": integrated_context,
        "metadata": {
            "scraped_doc_ref": f"scraped_data/{norm_scraped['id']}",
            "whisper_doc_ref": f"whisper_flow_data/{norm_whisper['id']}",
            "matched_keywords": matched_concepts,
            "fusion_timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
    }

def run_pipeline():
    print("=" * 80)
    print("RUNNING FUSION PIPELINE")
    print("=" * 80)
    
    db = get_firestore_client()
    
    scraped_docs = list(db.collection("scraped_data").limit(10).stream())
    whisper_docs = list(db.collection("whisper_flow_data").limit(10).stream())
    
    if not scraped_docs or not whisper_docs:
        print("Error: Missing source data in Firestore.")
        return
        
    print(f"Loaded {len(scraped_docs)} scraped documents and {len(whisper_docs)} class transcripts.")
    
    threshold = 0.4  # Defensible threshold (e.g. requires at least one title keyword match or multiple summary matches)
    fusions_written = []
    
    for w_doc in whisper_docs:
        # Standardize top-level JSON structure
        norm_whisper = normalize_document(w_doc.to_dict())
        print(f"\n[WISPR FLOW CLASS]: {norm_whisper['title']} ({norm_whisper['id']})")
        
        for s_doc in scraped_docs:
            # Standardize top-level JSON structure
            norm_scraped = normalize_document(s_doc.to_dict())
            print(f"  [SCRAPED REF]: {norm_scraped['title']} ({norm_scraped['id']})")
            
            score, matched_concepts = calculate_relevance(norm_scraped, norm_whisper)
            print(f"  Relevance Score: {score:.2f} (Matched: {matched_concepts})")
            
            if score >= threshold:
                print(f"  --> MATCH ACCEPTED (Score {score:.2f} >= Threshold {threshold})")
                fused_doc = fuse_records(norm_scraped, norm_whisper, score, matched_concepts)
                
                # Write to Firestore
                doc_ref = db.collection("fusion_data").document()
                doc_ref.set(fused_doc)
                print(f"  --> Successfully wrote fusion record. ID: {doc_ref.id}")
                
                # Read back & Verify
                verify_snapshot = doc_ref.get()
                if verify_snapshot.exists:
                    print(f"  --> VERIFICATION: Read back validation for fused ID {doc_ref.id} was SUCCESSFUL.")
                    fusions_written.append(doc_ref.id)
            else:
                print(f"  --> MATCH REJECTED (Score {score:.2f} < Threshold {threshold})")
                    
    print("\n" + "=" * 80)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 80)
    print(f"Fusions Written & Validated: {fusions_written}")

if __name__ == "__main__":
    run_pipeline()
