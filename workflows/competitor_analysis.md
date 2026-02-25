# Competitor Content Intelligence Workflow

## Overview
This workflow analyzes a client SKU against competitors to identify improvement areas and generate Amazon-compliant content recommendations.

## Objective
Compare client SKU content to category competitors, identify gaps vs. top performers, and generate 3 actionable recommendations with competitor references and Amazon guideline citations.

## Prerequisites
- CSV data with SKU information (`asin_data_filled.csv`)
- OpenAI API key configured in `.env`
- Python dependencies installed (`pip install -r requirements.txt`)

## Inputs
- **SKU ID** (product_id from CSV) - Required
- **Number of recommendations** (default: 3) - Optional

## Process Flow

### Step 1: Load Data
**Tool**: `tools/utils/data_loader.py`

```python
from tools.utils.data_loader import SKUDataLoader

loader = SKUDataLoader('asin_data_filled.csv')
loader.load_data()

# Get target SKU
target_sku = loader.get_sku_by_id('B0BGR4FTZS')
```

**Output**: SKU dictionary with all fields

**Edge Cases**:
- SKU not found → Return error, ask user to verify SKU ID
- Missing/empty fields → Flag in analysis, use defaults

---

### Step 2: Identify Competitors
**Tool**: `tools/utils/data_loader.py`

```python
# Primary: Category-based
competitors = loader.get_competitors_by_category(target_sku_id)

# Secondary: TF-IDF similarity
similar_skus = loader.calculate_tfidf_similarity(
    target_sku_id,
    similarity_threshold=0.3
)

# Get top performers for patterns
top_performers = loader.get_top_performers(n=10)
```

**Strategy**:
1. **Primary match**: All SKUs in same `retailer_category_node`
2. **Secondary match**: TF-IDF cosine similarity > 0.3
3. **Rank weighting**: Weight insights by 1/rank (top performers get 2x weight)

**Output**: List of competitor SKU dictionaries

**Edge Cases**:
- No category match → Use TF-IDF only
- < 5 competitors → Use top 10 performers as benchmark

---

### Step 3: Analyze Target SKU
**Tool**: `tools/core/analyze_sku_content.py`

```python
from tools.core.analyze_sku_content import SKUContentAnalyzer

analyzer = SKUContentAnalyzer(target_sku)
target_analysis = analyzer.analyze()
```

**Metrics Calculated**:
- Title: length, word count, structure, issues
- Bullets: count, avg/max/min length, benefit opening
- Description: length, word count, completeness
- Keywords: top terms, category-specific frequency
- Completeness: 0-100 score based on content quality

**Output**: Complete analysis dictionary

---

### Step 4: Compare Against Competitors
**Tool**: `tools/core/compare_competitors.py`

```python
from tools.core.compare_competitors import CompetitorComparator

comparator = CompetitorComparator(
    target_sku,
    competitors,
    top_performer_threshold=10
)
comparison = comparator.compare()
```

**Analysis Includes**:
- **Category benchmarks**: Weighted averages for all metrics
- **Top performer patterns**: What rank 1-10 SKUs do differently
- **Keyword insights**: Category keyword usage comparison
- **Content gaps**: Where target underperforms
- **Relative performance**: Percentile rankings

**Output**: Comprehensive comparison dictionary

---

### Step 5: Validate Compliance
**Tool**: `tools/core/validate_compliance.py`

```python
from tools.core.validate_compliance import ComplianceValidator

validator = ComplianceValidator(target_sku)
compliance = validator.validate_all()
```

**Rules Checked** (Universal Amazon Guidelines):
- **Title**: No ALL CAPS, no promo, no seller info, proper caps
- **Bullets**: No promo, no seller info, proper format
- **Description**: No ALL CAPS, no promo, no seller info

**Output**: Violations grouped by field and severity

---

### Step 6: Generate Recommendations
**Tool**: `tools/generators/generate_recommendations.py`

```python
from tools.generators.generate_recommendations import RecommendationGenerator

rec_gen = RecommendationGenerator(
    target_analysis,
    comparison,
    compliance
)
result = rec_gen.generate(num_recommendations=3)
recommendations = result['recommendations']
```

**LLM Process**:
1. Format comprehensive prompt with all context
2. Call OpenAI GPT-4 with structured output request
3. Parse JSON response
4. Validate recommendation structure
5. Verify suggested text passes compliance rules
6. Sort by priority and impact

**Fallback**: If LLM fails, generate rule-based recommendations

**Output**: List of 3 recommendations with competitor refs and guidelines

---

### Step 7: Generate Report
**Tool**: `tools/generators/generate_report.py`

```python
from tools.generators.generate_report import ReportGenerator

report_gen = ReportGenerator(
    target_analysis,
    comparison,
    compliance,
    recommendations
)

# Generate markdown
report_md = report_gen.generate_full_report()

# Save to file
report_gen.save_report(f'.tmp/{target_sku_id}_report.md')
```

**Report Sections**:
1. Executive Summary with health score
2. Current State Analysis (metrics table)
3. Competitor Benchmarks (top performer patterns)
4. Compliance Report (violations)
5. Top 3 Recommendations (detailed)
6. Implementation Checklist

**Output**: Comprehensive Markdown report saved to `.tmp/`

---

## Outputs

### Primary Deliverables
1. **Markdown Report**: `.tmp/{sku}_report.md`
   - Full analysis with comparison tables
   - 3 actionable recommendations
   - Competitor references
   - Guideline citations

2. **JSON Data** (optional): `.tmp/{sku}_analysis.json`
   - Structured data for programmatic access

### Key Information
- ✅ Health score (0-100)
- ✅ Compliance status
- ✅ Top 3 recommendations with priority/impact
- ✅ Competitor examples from actual data
- ✅ Amazon guideline citations
- ✅ Implementation checklist

---

## Edge Cases & Error Handling

### Data Quality Issues
**Problem**: Empty bullets, missing description
**Handling**: Flag in report, adjust metrics calculations, note in recommendations

### No Competitors Found
**Problem**: Unique product or incorrect category
**Handling**: Fall back to top 10 overall performers for benchmarks

### LLM API Failure
**Problem**: OpenAI API timeout or error
**Handling**: Retry 2x with exponential backoff, then use rule-based fallback recommendations

### Invalid Recommendations
**Problem**: LLM returns malformed JSON or non-compliant suggestions
**Handling**: Validate structure, verify compliance, filter invalid, use fallback if < 3 valid

### Missing API Key
**Problem**: OPENAI_API_KEY not in environment
**Handling**: Raise clear error, point to `.env.template`, halt execution

---

## Performance Considerations

**Typical Execution Time**: 15-30 seconds
- Data loading: 1-2s
- Analysis: 2-3s
- TF-IDF calculation: 2-4s
- LLM call: 5-15s (depends on API)
- Report generation: 1-2s

**Token Usage**: ~2000-3000 tokens per analysis
**Est. Cost**: $0.01-0.02 per SKU (using gpt-4o)

**Optimization Tips**:
- Cache TF-IDF matrix after first calculation
- Reuse loaded data for batch processing
- Use `gpt-4o-mini` for development/testing
- Batch similar SKUs to reduce API calls

---

## Usage Examples

### Command Line
```bash
# Run full analysis
python tools/run_analysis.py --sku B0BGR4FTZS

# Batch mode
python tools/run_analysis.py --batch --all-skus
```

### Dashboard
```bash
# Start interactive dashboard
streamlit run tools/dashboard/app.py

# Select SKU from dropdown
# View real-time analysis and recommendations
```

### Python Script
```python
from tools.utils.data_loader import SKUDataLoader
from tools.core.analyze_sku_content import SKUContentAnalyzer
from tools.core.compare_competitors import CompetitorComparator
from tools.core.validate_compliance import ComplianceValidator
from tools.generators.generate_recommendations import RecommendationGenerator
from tools.generators.generate_report import ReportGenerator

# Load data
loader = SKUDataLoader()
loader.load_data()

# Get SKU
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

# Recommendations
rec_gen = RecommendationGenerator(analysis, comparison, compliance)
result = rec_gen.generate()

# Report
report_gen = ReportGenerator(analysis, comparison, compliance, result['recommendations'])
report_gen.save_report(f'.tmp/{sku_id}_report.md')

print(f"✅ Analysis complete: .tmp/{sku_id}_report.md")
```

---

## Success Criteria
- ✅ Analysis completes without errors
- ✅ 3 specific recommendations generated
- ✅ Each recommendation includes competitor example + guideline citation
- ✅ All suggestions pass compliance validation
- ✅ Report saved in Markdown format
- ✅ Execution time < 30 seconds

---

## Maintenance Notes

**When to Update**:
- Amazon guideline changes → Update `tools/utils/guidelines.py`
- New product categories → Add category-specific patterns
- Better prompts discovered → Update `prompts/recommendation_prompt.txt`
- LLM model upgrade → Update `tools/utils/llm_client.py` model parameter

**Version History**:
- v1.0 (2026-01-24): Initial implementation for CommerceIQ assignment

---

**Workflow Author**: WAT Framework (Workflows, Agents, Tools)
**Last Updated**: 2026-01-24
