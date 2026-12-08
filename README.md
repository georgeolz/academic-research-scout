# Academic Research Scout

A modular Python automation pipeline that matches a researcher's academic profile against faculty publications using the OpenAlex API and Google Gemini.

## What It Does
- **Interest Scoring (`research_tools.py`):** Compares user research interests against faculty profiles using keyword overlap scoring.
- **Publication Lookup (`publication_tools.py`):** Queries the OpenAlex REST API to find authors, fetch recent papers (2022+), filter out errata/corrections, and reconstruct abstracts.
- **AI Synthesis (`ai_tools.py`):** Generates concise relevance summaries for top-matching researchers and papers using Gemini with built-in rate-limit retries.
- **Checkpointed Reporting (`main.py`, `file_tools.py`):** Saves incremental progress to `results/report.txt` after every researcher so long runs never lose data.

## Setup & How to Run

### 1. Install Required Libraries
Python needs two external packages (`google-genai` and `requests`) to run this project. Install them via terminal:
```bash
pip install -r requirements.txt
```

### 2. Set Your API Key & Email
1. Set your Gemini API key as an environment variable:
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```
2. Open `publication_tools.py` and replace `YOUR_EMAIL_HERE` in `HEADERS` with your email (required by OpenAlex for polite API access).

### 3. Create Your Input Data
Create a `data/` folder and a `results/` folder in the project root, then add two files inside `data/`:

**`data/research_profile.txt`** (must include these two section headers ending with colons):
```text
CORE RESEARCH INTERESTS:
biochemistry, molecular biology, enzyme kinetics

ADDITIONAL INTERESTS:
protein folding, metabolic pathways
```

**`data/researchers.csv`** (must include these exact column headers):
```csv
name,institution,department,profile_url,research_interests
Dr. Jane Doe,University of Oxford,Biochemistry,https://example.edu/jdoe,"enzyme kinetics, structural biology"
```

### 4. Run the Pipeline
```bash
python main.py
```
The final ranked report will be saved to `results/report.txt`.