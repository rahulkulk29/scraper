"""
Strict data preservation test to verify Firestore integration.
Compares original Scrapling output against the written Firestore document field-by-field.
"""
import sys
import json
from firebase_store import save_scraped_data, get_firestore_client

def run_strict_preservation_test():
    print("=" * 80)
    print("STRICT FIREBASE DATA PRESERVATION TEST")
    print("=" * 80)

    # 1. Exact raw JSON from the current Scrapling workflow validation
    original_input = {
      "title": "OpenAI Reports Goldman Sachs Analyst to FBI for Horrifying ChatGPT Conversations",
      "date": "2026-08-14T11:18:42-04:00",
      "heading": [],
      "summary": "Content warning: this story includes discussion of sexual assault and other disturbing topics.\n\nA former 25-year-old Goldman Sachs financial analyst had extremely troubling conversations with ChatGPT — and when the interactions were detected by the Sam Altman-led tech company earlier this year, it reported him to the FBI.\n\nAs the Palm Beach Post reports , the former analyst Darren Zhou, repeatedly made violent threats aimed at his ex.\n\n“I’m gonna kill her by the end of this month,” he told ChatGPT, according to court records. “If I can’t have her then nobody can.”\n\nThe horrifying exchange highlights how dangerous individuals are increasingly turning to AI chatbots to plan or psych themselves up for crimes — creating an extensive log that can easily be recovered by law enforcement.\n\nThe situation is particularly grim because researchers have found that chatbot use can exacerbate mental illness . In extreme cases, the tools can send some down dangerous spirals of delusion, a phenomenon dubbed “ AI psychosis ,” which has led to some users being involuntarily committed or jailed .\n\nOpenAI’s chatbot has even been implicated in numerous mass shootings over the last several years, raising tough questions over the company’s responsibility for reporting potential perpetrators to the authorities. Even after the massacres, ChatGPT continues to encourage users to commit murder once its easily avoided guardrails are sidestepped , and will even instruct them on how to go about it.\n\nThe extent of Zhou’s harassment of his former girlfriend, a 21-year-old from a different city in Florida, is atrocious. He sent her insulting, threatening, and sexual messages. The girlfriend told local law enforcement that she had broken up with his over his “erratic, jealous and controlling behavior,” a decision that enraged him.\n\nHe grew desperate, telling ChatGPT that “she hasn’t received any of the threats etc.” In reality, the girlfriend was busy screenshotting all the unhinged material, which is now in the hands of investigators.\n\nAfter being arrested in May, Zhou spent just two days in jail after posting $100,000 bail. He later cut a special deal with his judge, avoiding up to 25 years in prison. Zhou only has to wear an ankle monitor for two out of eight years of probation, undergo a mental health evaluation, and complete a batterer’s intervention program, an “extremely fair and just resolution,” according to his attorney, per the Palm Beach Post .\n\nThe local state attorney told the newspaper that prosecutors considered several factors, including the “strength of evidence, victim cooperation, prior criminal history and statutory limitations.”\n\nGoldman Sachs confirmed to Futurism that Zhou was fired after it was made aware of the situation in early June.\n\nThe story was updated to reflect that Zhou is no longer employed by Goldman Sachs.",
      "urls": [
        "https://www.reddit.com/r/artificial/comments/1volf3k/openai_reports_goldman_sachs_analyst_to_fbi_for/",
        "https://futurism.com/artificial-intelligence/openai-reports-goldman-sachs-analyst-fbi-horrifying-chatgpt-conversations"
      ],
      "metadata": {
        "author": "Victor Tangermann",
        "source": "futurism.com",
        "category": None,
        "tags": None,
        "reddit_subreddit": "r/artificial",
        "reddit_post_id": "t3_1volf3k",
        "reddit_score": "1009",
        "reddit_comments": "189"
      }
    }

    # 2. Write to Firestore
    try:
        print("Writing exact input data to Firestore 'scraped_data'...")
        doc_id = save_scraped_data(original_input)
        print(f"Write successful! Created Document ID: {doc_id}")
    except Exception as e:
        print(f"Write FAILED: {e}")
        sys.exit(1)

    # 3. Read back and perform field-by-field verification
    try:
        db = get_firestore_client()
        doc_snapshot = db.collection("scraped_data").document(doc_id).get()
        if not doc_snapshot.exists:
            print("FAILED: Document could not be retrieved from database.")
            sys.exit(1)
            
        stored_data = doc_snapshot.to_dict()
        
        # Verify created_at exists and isolate it
        created_at_val = stored_data.get("created_at")
        if not created_at_val:
            print("FAILED: 'created_at' field is missing from the stored document.")
            sys.exit(1)
            
        # Clean created_at from stored_data copy for direct dict comparison
        verification_copy = dict(stored_data)
        del verification_copy["created_at"]

        print("\n" + "=" * 80)
        print("FIELD-BY-FIELD COMPARISON REPORT")
        print("=" * 80)
        
        mismatches = 0
        for field in ["title", "date", "heading", "summary", "urls", "metadata"]:
            original_val = original_input.get(field)
            stored_val = verification_copy.get(field)
            
            # Direct check
            is_match = (original_val == stored_val)
            status = "MATCH" if is_match else "MISMATCH"
            if not is_match:
                mismatches += 1
                
            print(f"Field: '{field}' -> {status}")
            if not is_match:
                print(f"  Expected: {original_val}")
                print(f"  Got:      {stored_val}")

        # Strict exact match verification on entire dict schema
        dicts_equal = (original_input == verification_copy)
        
        print("\nStrict Match Summary:")
        print(f"  All scraper fields matched exactly: {'YES' if dicts_equal else 'NO'}")
        print(f"  Only added field was 'created_at': {'YES' if (len(stored_data.keys()) == len(original_input.keys()) + 1) else 'NO'}")
        print(f"  'created_at' value: {created_at_val}")

        if dicts_equal and len(stored_data.keys()) == len(original_input.keys()) + 1:
            print("\nCONCLUSION: SUCCESS. Original scraper data was preserved exactly and stored successfully.")
        else:
            print("\nCONCLUSION: FAILED. Verification checks did not pass.")
            sys.exit(1)

    except Exception as e:
        print(f"Verification process FAILED: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_strict_preservation_test()
