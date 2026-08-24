"""
Normalization module. Maps both scraped_data and whisper_flow_data documents
to a strict common JSON schema representation for downstream fusion processing.
"""
def normalize_document(doc_data):
    """
    Standardizes any document from scraped_data or whisper_flow_data into the common JSON schema:
    { "id": "", "title": "", "date": null, "heading": [], "summary": "", "urls": [], "source": "", "metadata": {} }
    """
    # Verify input dict exists
    d = doc_data or {}
    
    # Map common properties directly
    return {
        "id": d.get("id") or "",
        "title": d.get("title") or "",
        "date": d.get("date"),
        "heading": d.get("heading") or [],
        "summary": d.get("summary") or "",
        "urls": d.get("urls") or [],
        "source": d.get("source") or "",
        "metadata": d.get("metadata") or {}
    }
