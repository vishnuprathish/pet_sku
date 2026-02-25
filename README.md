# Competitor Content Intelligence

**Amazon SKU Content Analyzer — WAT Framework**

---

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure OpenAI API Key

Copy `.env.template` to `.env` and add your key:

```bash
OPENAI_API_KEY=[your key goes here]
```

### 3. Launch Dashboard

```bash
streamlit run tools/dashboard/app.py
```

Open the URL displayed in terminal (typically http://localhost:8501)

### 4. Analyze a SKU

1. Select any product from the dropdown (default: first SKU)
2. Click "Analyze SKU" button
3. View:
   - Health score (0-100)
   - Metrics comparison vs competitors
   - Top performer insights
   - Compliance status
   - 3 prioritized recommendations
4. Download the full Markdown report

---

## What This Does

Analyzes Amazon product listings by comparing a target SKU to category competitors and generating specific, actionable recommendations to improve content performance.

### Key Features

- **Intelligent Competitor Identification**: Dual strategy using category grouping + TF-IDF similarity
- **Rank-Weighted Insights**: Emphasizes patterns from top performers (rank 1-10 get 2x weight)
- **Universal Compliance Validation**: Rule-based checking against Amazon's universal content guidelines
- **AI-Powered Recommendations**: GPT-4 generates 3 specific suggestions with:
  - Current vs. suggested text (ready to use)
  - Competitor examples from actual data
  - Amazon guideline citations
  - Compliance verification
- **Interactive Dashboard**: Streamlit interface for ongoing use
- **Comprehensive Reports**: Markdown output with full analysis

### Input

- **SKU ID** from `asin_data_filled.csv`
- Example: `B0BGR4FTZS` (Gatorlyte Powder Orange)

### Output

1. **Health Score**: 0-100 based on completeness and compliance
2. **Metrics Table**: Current vs category average vs top 10
3. **Top 3 Recommendations**: Prioritized by impact with specific text changes
4. **Competitor References**: Actual SKU examples showing best practices
5. **Guideline Citations**: Specific Amazon rules with references
6. **Full Report**: Downloadable Markdown with implementation checklist

---

## Project Structure

```
pet_sku/
├── README.md                           This file
├── requirements.txt                    Python dependencies
├── .env                                OpenAI API key (gitignored)
├── CLAUDE.md                           WAT framework instructions
│
├── asin_data_filled.csv                Product data (30 SKUs)
├── styleguide.pdf                      Amazon content guidelines (gitignored)
│
├── workflows/
│   └── competitor_analysis.md          Complete SOP workflow
│
├── prompts/
│   └── recommendation_prompt.txt       LLM prompt template
│
├── tools/
│   ├── core/                           Analysis modules
│   │   ├── analyze_sku_content.py      SKU metrics extraction
│   │   ├── compare_competitors.py      Competitor benchmarking
│   │   └── validate_compliance.py      Rule-based compliance checking
│   │
│   ├── generators/                     Output generation
│   │   ├── generate_recommendations.py LLM orchestration
│   │   └── generate_report.py          Markdown report creation
│   │
│   ├── utils/                          Shared utilities
│   │   ├── data_loader.py              CSV loading, TF-IDF similarity
│   │   ├── llm_client.py               OpenAI API wrapper
│   │   └── guidelines.py               Universal Amazon rules
│   │
│   └── dashboard/
│       └── app.py                      Streamlit dashboard (main UI)
│
├── examples/                           Example outputs
│   ├── B0BGR4FTZS_report.md
│   └── B0D6N5FZ29_report.md
│
└── .tmp/                               Generated outputs (disposable)
    ├── {sku}_analysis.json
    ├── {sku}_recommendations.json
    └── {sku}_report.md
```

---

## Usage Examples

### Method 1: Interactive Dashboard (Recommended)

```bash
streamlit run tools/dashboard/app.py
```

**Features**:
- Dropdown to select any SKU
- Real-time analysis (15-30 seconds)
- Visual health score display
- Expandable recommendation cards
- Download button for full report

### Method 2: Python Script

```python
from tools.utils.data_loader import SKUDataLoader
from tools.core.analyze_sku_content import SKUContentAnalyzer
from tools.core.compare_competitors import CompetitorComparator
from tools.core.validate_compliance import ComplianceValidator
from tools.generators.generate_recommendations import RecommendationGenerator
from tools.generators.generate_report import ReportGenerator

# Load data
loader = SKUDataLoader('asin_data_filled.csv')
loader.load_data()

# Get target SKU
sku_id = 'B0BGR4FTZS'
target = loader.get_sku_by_id(sku_id)
competitors = loader.get_competitors_by_category(sku_id)

# Analyze
analyzer = SKUContentAnalyzer(target)
analysis = analyzer.analyze()

# Compare
comparator = CompetitorComparator(target, competitors)
comparison = comparator.compare()

# Validate
validator = ComplianceValidator(target)
compliance = validator.validate_all()

# Generate recommendations
rec_gen = RecommendationGenerator(analysis, comparison, compliance)
result = rec_gen.generate(num_recommendations=3)

# Create report
report_gen = ReportGenerator(analysis, comparison, compliance, result['recommendations'])
report_gen.save_report(f'.tmp/{sku_id}_report.md')

print(f"Analysis complete: .tmp/{sku_id}_report.md")
```

### Method 3: Workflow Execution

See [workflows/competitor_analysis.md](workflows/competitor_analysis.md) for the complete SOP with step-by-step process, edge case handling, and performance considerations.

---

## Architecture: WAT Framework

### Design Philosophy

- **Workflows** (Layer 1): Plain language SOPs defining what to do
- **Agents** (Layer 2): AI orchestration and decision-making
- **Tools** (Layer 3): Deterministic Python execution

This separation ensures reliability — probabilistic AI handles reasoning while deterministic code handles execution.

### Key Design Decisions

#### 1. Universal Guidelines Extraction
- Extracted category-agnostic principles from Amazon guidelines
- Focus on universal rules: no promo, proper caps, no seller info, etc.

#### 2. Dual Competitor Identification
- **Primary**: Category-based grouping (`retailer_category_node`)
- **Secondary**: TF-IDF similarity (cosine > 0.3 threshold)
- Combines exact category match with content similarity

#### 3. Rank-Weighted Insights
- Weight = `(1 / rank) * 2` for top 10 performers
- Emphasizes what actually drives rankings
- Prevents low-quality listings from skewing benchmarks

#### 4. LLM Integration Strategy
- **Primary**: OpenAI GPT-4o for creative, context-aware recommendations
- **Structured output**: JSON format with validation
- **Retry logic**: 2x with exponential backoff
- **Fallback**: Rule-based recommendations if LLM fails
- **Compliance verification**: All suggestions validated against rules

#### 5. Deterministic Compliance
- 100% rule-based validation (no ML)
- Regex pattern matching for accuracy
- Zero false positives

---

## Assumptions

### Data Assumptions

1. **Category Consistency**: All SKUs in `asin_data_filled.csv` are in the same broad category (Health & Household > Electrolyte Replacements)
2. **Ranking System**: Lower numbers indicate better performance (`avg_rank_search`, `avg_rank_category`)
3. **Data Quality**: Some SKUs may have empty bullets or truncated descriptions — handled gracefully

### Guideline Assumptions

4. **Universal Principles**: Guidelines contain universal rules applicable across categories
5. **Content Focus**: Text optimization only (images out of scope)

### Operational Assumptions

6. **OpenAI API**: Key provided and functional, stored securely in `.env`
7. **Execution Time**: 15-30 seconds typical per SKU

---

## Technical Details

### Dependencies

- **pandas**: CSV manipulation, data grouping, filtering
- **scikit-learn**: TF-IDF vectorization for competitor similarity
- **openai** (>=1.12.0): GPT-4 integration with structured outputs
- **streamlit**: Interactive dashboard
- **python-dotenv**: Secure credential management

### Compliance Rules Engine

Universal Amazon guidelines implemented as structured Python rules:

```python
class ComplianceRule:
    - rule_id: Unique identifier
    - category: title | bullets | description
    - check_function: Python function (deterministic)
    - violation_message: Human-readable error
    - guideline_reference: Specific Amazon rule citation
    - severity: high | medium | low
```

**Rule Categories**:
- **Title Rules** (6 rules): No ALL CAPS, no promo, no seller info, proper caps, no symbols
- **Bullet Rules** (4 rules): No promo, no seller info, proper format, specific (not vague)
- **Description Rules** (3 rules): No ALL CAPS, no promo, no seller info

### TF-IDF Similarity

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Vectorize combined text (title + bullets + description)
vectorizer = TfidfVectorizer(max_features=500, stop_words='english')
tfidf_matrix = vectorizer.fit_transform(corpus)

# Calculate cosine similarity
similarities = cosine_similarity(target_vector, tfidf_matrix)

# Threshold: 0.3 (30% similarity minimum)
```

### LLM Prompt Structure

See [prompts/recommendation_prompt.txt](prompts/recommendation_prompt.txt) for the complete template.

**Context Provided to GPT-4**:
1. Current SKU full analysis (title, bullets, description with metrics)
2. Competitor benchmarks (weighted averages, percentiles)
3. Top performer patterns (rank 1-10 insights)
4. Compliance violations (current issues)
5. Amazon universal guidelines (full rules)
6. Output format specification (JSON schema)

**Output Format**:
```json
{
  "recommendations": [
    {
      "priority": "high|medium|low",
      "impact": "high|medium|low",
      "category": "title|bullets|description",
      "current": "exact current text",
      "suggested": "improved version ready to use",
      "rationale": "why this helps (2-3 sentences)",
      "competitor_example": {
        "sku": "B0XXX",
        "brand": "Brand Name",
        "excerpt": "relevant text showing pattern"
      },
      "guideline_citation": "specific Amazon rule reference",
      "compliance_status": "compliant"
    }
  ]
}
```

### Health Score Calculation

```python
health_score = min(100, max(0,
    content_completeness_score - (compliance_violations * 5)
))
```

- **Completeness Score** (0-100): Based on title length, bullet count, description completeness
- **Compliance Penalty**: -5 points per violation
- **Thresholds**: 80+ Excellent, 60-79 Needs Work, <60 Critical Issues

---

## Performance

- **Time**: 15-30 seconds per SKU
- **Cost**: ~$0.01-0.02 per analysis (GPT-4o)
- **Tokens**: ~2000-3000 per request

**Optimization tips**:
1. Cache TF-IDF matrix — calculate once, reuse for batch processing
2. Streamlit `@st.cache_data` for data caching
3. Use `gpt-4o-mini` for dev/testing (10x cheaper)
4. Batch similar SKUs to reduce API calls

---

## Extending the Project

- Add more product categories
- Implement A/B testing tracking
- Export to Google Sheets
- Batch processing mode
- Historical performance tracking
- Category-specific rules engine

---

**Built with**: WAT Framework (Workflows, Agents, Tools)
**Powered by**: OpenAI GPT-4 + Universal Amazon Guidelines
