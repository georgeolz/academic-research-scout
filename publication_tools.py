import requests
import re
import time

# OpenAlex asks that requests include an email for polite access.
# Replace with any email you control — no verification is done.
HEADERS = {
    "User-Agent": "AcademicResearchScout/1.0 (mailto:YOUR_EMAIL_HERE)"
}


def clean_author_name(name):
    name = re.sub(r"\b(Dr|Prof|Mr|Mrs|Ms)\.?\b", "", name, flags=re.IGNORECASE)
    name = re.sub(r"\([^)]*\)", "", name)
    name = " ".join(name.split())
    return name.strip()


def find_author(author_name, institution_name):
    url = "https://api.openalex.org/authors"
    params = {
        "search": author_name,
        "per_page": 25
    }
    for attempt in range(3):
        try:
            response = requests.get(url, params=params, timeout=15, headers=HEADERS)
            data = response.json()
            if "results" in data:
                return data["results"]
            print(f"      [OpenAlex] unexpected response, retrying...")
            time.sleep(5)
        except Exception as e:
            print(f"      [OpenAlex] error: {e} — retrying...")
            time.sleep(5)
    return []


def get_author_id(author_name, institution_name):
    cleaned = clean_author_name(author_name)

    candidates = find_author(cleaned, institution_name)

    if not candidates:
        parts = cleaned.split()
        if len(parts) > 2:
            shortened = f"{parts[0]} {parts[-1]}"
            candidates = find_author(shortened, institution_name)

    if not candidates:
        return None

    COMMON_WORDS = {"university", "of", "the", "college", "institute", "school", "and"}

    inst_words = [w.lower() for w in institution_name.split() if w.lower() not in COMMON_WORDS]

    if not inst_words:
        return None

    inst_keyword = max(inst_words, key=len)

    for c in candidates:
        institutions = c.get("last_known_institutions") or []
        for inst in institutions:
            inst_name = inst.get("display_name", "").lower()
            if inst_keyword in inst_name:
                return c["id"].split("/")[-1]

    return None


def get_papers_by_author(author_id, year_from=2022):
    url = "https://api.openalex.org/works"
    params = {
        "filter": f"authorships.author.id:{author_id},from_publication_date:{year_from}-01-01",
        "per_page": 10,
        "sort": "publication_date:desc"
    }
    for attempt in range(3):
        try:
            response = requests.get(url, params=params, timeout=15, headers=HEADERS)
            data = response.json()
            if "results" in data:
                return data["results"]
            print(f"      [OpenAlex] unexpected response, retrying...")
            time.sleep(5)
        except Exception as e:
            print(f"      [OpenAlex] error: {e} — retrying...")
            time.sleep(5)
    return []


def decode_abstract(inverted_index):
    if not inverted_index:
        return "(no abstract available)"
    positions = {}
    for word, indexes in inverted_index.items():
        for i in indexes:
            positions[i] = word
    ordered = [positions[i] for i in sorted(positions)]
    return " ".join(ordered)


def is_real_paper(paper):
    title = paper.get("title", "") or ""
    title_lower = title.lower()

    skip_words = ["reviewer #", "author response", "author correction",
                  "erratum", "corrigendum", "retraction"]

    for word in skip_words:
        if word in title_lower:
            return False

    return True