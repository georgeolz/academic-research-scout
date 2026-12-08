import time
from file_tools import load_researchers, load_profile, parse_profile, clean_list, save_report
from research_tools import compare_interests
from publication_tools import get_author_id, get_papers_by_author, decode_abstract, is_real_paper
from ai_tools import summarize_paper, summarize_researcher

# Load profile
profile_text = load_profile("data/research_profile.txt")
profile = parse_profile(profile_text)
my_interests = clean_list(profile["CORE RESEARCH INTERESTS"]) + clean_list(profile["ADDITIONAL INTERESTS"])

# Load researchers
researchers = load_researchers("data/researchers.csv")

# Score and sort
scored = []
for r in researchers:
    their_interests = clean_list(r["research_interests"])
    match = compare_interests(my_interests, their_interests)
    scored.append({
        "researcher": r,
        "score": match["score"],
        "matched": match["matched"],
    })

scored.sort(key=lambda x: x["score"], reverse=True)

# Build report
report_lines = []

report_lines.append("=" * 60)
report_lines.append("ACADEMIC RESEARCH SCOUT — REPORT")
report_lines.append("=" * 60)
report_lines.append(f"Total researchers scanned: {len(scored)}")
report_lines.append(f"Sorted by interest overlap (highest first).")
if scored:
    top = scored[0]
    report_lines.append(f"Top match: {top['researcher']['name']} (score: {top['score']})")
report_lines.append("=" * 60)

papers_found_count = 0
ai_calls = 0

for idx, entry in enumerate(scored, start=1):
    r = entry["researcher"]
    print(f"\n[{idx}/{len(scored)}] {r['name']}")

    report_lines.append(f"\nRESEARCHER: {r['name']}")
    report_lines.append(f"Institution: {r['institution']}")
    report_lines.append(f"Department: {r['department']}")
    report_lines.append(f"Profile: {r['profile_url']}")
    report_lines.append(f"Match score: {entry['score']}")
    report_lines.append(f"Matched words: {entry['matched']}")
    report_lines.append("-" * 60)

    # AI summary of the researcher
    print(f"  [AI] Summarizing researcher...")
    researcher_summary = summarize_researcher(r["name"], r["research_interests"], profile_text)
    ai_calls += 1
    report_lines.append(f"\nOverall relevance (AI):")
    report_lines.append(f"  {researcher_summary}")
    report_lines.append("-" * 60)

    # Find author
    author_id = get_author_id(r["name"], r["institution"])
    if not author_id:
        report_lines.append("No matching author found on OpenAlex.")
        report_lines.append("=" * 60)
        save_report("results/report.txt", "\n".join(report_lines))
        continue

    papers = get_papers_by_author(author_id)
    real_papers = [p for p in papers if is_real_paper(p)]

    if not real_papers:
        report_lines.append("No suitable recent publication found (2022+).")
        report_lines.append("=" * 60)
        save_report("results/report.txt", "\n".join(report_lines))
        continue

    papers_found_count += 1

    # Sort papers by relevance to my interests
    def paper_relevance(p):
        title = p.get("title", "") or ""
        abstract = decode_abstract(p.get("abstract_inverted_index"))
        text = (title + " " + abstract).lower()
        return sum(1 for interest in my_interests if interest in text)

    real_papers_sorted = sorted(real_papers, key=paper_relevance, reverse=True)

    report_lines.append(f"\nRecent publications ({len(real_papers_sorted)} found since 2022):")

    # Show top 5 papers, AI-summarize only the top 1
    for i, p in enumerate(real_papers_sorted[:5]):
        title = p.get("title", "(no title)")
        year = p.get("publication_year", "?")
        doi = p.get("doi", "(no DOI)")
        abstract = decode_abstract(p.get("abstract_inverted_index"))

        report_lines.append(f"\n  [{year}] {title}")
        report_lines.append(f"  DOI: {doi}")
        report_lines.append(f"  Abstract: {abstract}")

        if i == 0:
            print(f"  [AI] Summarizing top paper...")
            paper_summary = summarize_paper(title, abstract, r["name"], profile_text)
            ai_calls += 1
            report_lines.append(f"  AI Summary: {paper_summary}")

    report_lines.append("=" * 60)

    # SAVE AFTER EVERY RESEARCHER — never lose progress
    save_report("results/report.txt", "\n".join(report_lines))

report_lines.append(f"\nResearchers with recent papers: {papers_found_count} of {len(scored)}")
report_lines.append(f"AI calls made: {ai_calls}")
report_lines.append("End of report.")

final_text = "\n".join(report_lines)
save_report("results/report.txt", final_text)

print("\n" + "=" * 60)
print("DONE. Report saved to results/report.txt")
print("=" * 60)