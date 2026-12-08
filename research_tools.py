STOP_WORDS = {"and", "or", "of", "the", "in", "on", "for", "to", "a", "an", "with", "by", "within", "via"}


def to_word_set(text):
    words = text.lower().split()
    filtered = [w for w in words if w not in STOP_WORDS]
    return set(filtered)


def compare_interests(profile_list, researcher_list):
    profile_text = " ".join(profile_list)
    researcher_text = " ".join(researcher_list)

    profile_words = to_word_set(profile_text)
    researcher_words = to_word_set(researcher_text)

    matched = profile_words & researcher_words
    return {"score": len(matched), "matched": sorted(matched)}

def count_with_papers(count):
    if count == 0:
        return "none"
    if count == 1:
        return "1 researcher"
    return f"{count} researchers"



