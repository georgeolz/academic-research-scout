import csv


def load_researchers(path):
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        researchers = list(reader)
    return researchers


def load_profile(path):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return content
def parse_profile(text):
    profile_data = {}
    current_key = None
    current_value = []

    for line in text.split("\n"):
        line = line.strip()

        if line == "":
            continue

        if line.endswith(":"):
            if current_key is not None:
                profile_data[current_key] = " ".join(current_value).strip()
            current_key = line[:-1].strip()
            current_value = []
        else:
            current_value.append(line)

    if current_key is not None:
        profile_data[current_key] = " ".join(current_value).strip()

    return profile_data

def clean_list(text):
    items = text.split(",")
    cleaned = [item.strip().lower() for item in items if item.strip() != ""]
    return cleaned

def save_report(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)