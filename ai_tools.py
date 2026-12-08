import time
import warnings
import os
from google import genai

warnings.filterwarnings("ignore")

client = genai.Client()

# Track whether we've hit the daily limit. If we have, stop calling entirely.
_daily_limit_hit = False


def get_llm_response(prompt):
    """Send a prompt to Gemini and RETURN the response text.
    Handles rate limits gracefully. Never hangs."""
    global _daily_limit_hit

    if _daily_limit_hit:
        raise Exception("Daily Gemini limit already hit — skipping.")

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            time.sleep(5)  # 12 calls/min, safely under 15/min free-tier cap
            return response.text
        except Exception as e:
            err = str(e).lower()

            # Detect daily limit — stop trying entirely
            if "per day" in err or "daily" in err or "quota_exceeded" in err:
                _daily_limit_hit = True
                raise Exception("Daily Gemini limit hit — no more AI calls today.")

            # Detect per-minute rate limit — wait 60s, retry once
            if "429" in err or "rate" in err or "quota" in err or "resource_exhausted" in err:
                if attempt < 2:
                    print("      [rate limit] waiting 60s before retry...")
                    time.sleep(60)
                    continue
                raise Exception("Rate limit stuck after retries.")

            # Any other error — give up immediately
            raise e

    raise Exception("All retries failed.")


def summarize_paper(paper_title, paper_abstract, researcher_name, profile_text):
    """Return a 2-3 sentence summary of how this paper connects to the user's background."""
    if not paper_abstract or paper_abstract == "(no abstract available)":
        return "(no abstract — summary skipped)"

    prompt = f"""You are helping a biochemistry graduate identify research overlap.

THE USER'S PROFILE:
{profile_text}

THE RESEARCHER: {researcher_name}

PAPER TITLE: {paper_title}

PAPER ABSTRACT:
{paper_abstract}

In 2-3 sentences, explain why this paper might be relevant to the user given their background. Be specific about which concepts connect. Do not use bullet points. Do not repeat the abstract. Just the explanation."""

    try:
        return get_llm_response(prompt).strip()
    except Exception as e:
        return f"(AI summary skipped: {e})"


def summarize_researcher(researcher_name, researcher_interests, profile_text):
    """Return a short paragraph on why this researcher overlaps with the user's interests."""
    prompt = f"""You are helping a biochemistry graduate decide whether to contact a researcher.

THE USER'S PROFILE:
{profile_text}

THE RESEARCHER'S NAME: {researcher_name}

THE RESEARCHER'S STATED INTERESTS:
{researcher_interests}

In 2-3 sentences, explain whether and why this researcher might be a good contact for the user, based on overlap between their interests and the user's background. Be honest — if overlap is weak, say so. Do not use bullet points."""

    try:
        return get_llm_response(prompt).strip()
    except Exception as e:
        return f"(AI summary skipped: {e})"