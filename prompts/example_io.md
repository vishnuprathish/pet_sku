# Example Input/Output Documentation

**CommerceIQ Assignment - Competitor Content Intelligence**

This document shows example prompts and responses for the LLM recommendation generation system.

---

## Overview

The system uses **OpenAI GPT-4o** to generate Amazon listing recommendations based on:
- Target SKU content analysis
- Competitor benchmarks with rank weighting
- Top performer patterns (rank 1-10)
- Compliance violations
- Universal Amazon guidelines

---

## Prompt Template

**Location**: `prompts/recommendation_prompt.txt`

**Template Variables** (dynamically filled):
- `{product_id}`, `{brand}`, `{category}`, `{rank}`
- `{title}`, `{title_length}`, `{title_word_count}`, `{title_issues}`
- `{bullet_count}`, `{bullet_details}`
- `{description}`, `{description_length}`
- `{completeness_score}`
- `{competitor_count}`, `{benchmark_*}` (various benchmarks)
- `{title_vs_avg}`, `{bullets_vs_avg}`, `{*_percentile}` (relative performance)
- `{top_performer_threshold}`, `{top_performer_count}`, `{top_performer_patterns}`
- `{category_keywords}`
- `{compliance_violations}`

---

## Example 1: Gatorlyte Powder Orange (B0BGR4FTZS)

### Input Context (Subset)

```
CURRENT SKU ANALYSIS
====================
Product ID: B0BGR4FTZS
Brand: Gatorlyte
Category: Health & Household › Electrolyte Replacements
Current Search Rank: #42

Title:
------
Text: "Gatorlyte Powder Orange, 16.9oz (Pack of 6)"
Length: 43 characters
Word Count: 6 words
Issues: None

Bullet Points: 7 total
---------------------------
Bullet #1: "Includes 6 Single Serve Powder Sticks of Gatorade Gatorlyte Rapid Rehydration Powder, each stick makes 16.9 (500ml) of Gatorlyte, Orange flavor"
Bullet #2: "When losing fluids and electrolytes due to exercise or heat, Gatorlyte provides athletes with rapid rehydration"
Bullet #3: "Gatorlyte contains 490mg of sodium and 5-electrolyte blend to help replace what is lost in sweat"
Bullet #4: "Rapid Rehydration Formula includes lower sugar, & no artificial sweeteners or flavors"
Bullet #5: "Gatorlyte is a powder stick with a flavor refresh of the rapid rehydration formula"
Bullet #6: "Product Note: Exposure to heat or sunlight may lead to melting/damage of product. Hence customers are expected to be available during the product delivery"
Bullet #7: "may contain Milk, soy, or wheat"

Description:
------------
Text: "Gatorlyte provides athletes with rapid rehydration and contains the following: 5-electrolyte blend, Lower sugar , & No artificial sweeteners or flavors. The key electrolyte in Gatorlyte, sodium, helps replace what is lost in sweat."
Length: 231 characters

Content Completeness Score: 100/100

COMPETITOR BENCHMARKS
=====================
Analyzed 133 competitors (weighted by performance rank)

Category Averages:
- Title Length: 130 chars
- Title Word Count: 22 words
- Bullet Count: 5
- Description Length: 487 chars

Your Position:
- Title: below average (28th percentile)
- Bullets: above average (68th percentile)
- Completeness: 94th percentile

TOP PERFORMER INSIGHTS (Rank 1-10)
===================================
5 top-performing competitors show these patterns:
- 🏆 60% mention "Sugar Free" or "Zero Sugar"
- 🏆 100% specify serving count in title

Common Keywords in Category:
- **Electrolyte**: 85% of competitors use this (4 avg mentions)
- **Hydration**: 72% of competitors use this (3 avg mentions)
- **Sugar**: 58% of competitors use this (2 avg mentions)

COMPLIANCE VIOLATIONS
=====================
- ❌ [LOW] Bullet #7: Bullet point does not start with capital letter
  Reference: Universal Guidelines, Page 5: Key Product Features
```

### Expected Output (JSON)

```json
{
  "recommendations": [
    {
      "priority": "high",
      "impact": "high",
      "category": "title",
      "current": "Gatorlyte Powder Orange, 16.9oz (Pack of 6)",
      "suggested": "Gatorlyte Rapid Rehydration Electrolyte Powder Orange, Sugar Free, 16.9oz (6-Pack)",
      "rationale": "Adding 'Rapid Rehydration' and 'Electrolyte' keywords improves search relevance as 85% of competitors mention 'Electrolyte' and 100% of top 10 performers include functional benefits in title. Adding 'Sugar Free' aligns with 60% of top performers. This increases title length to 86 chars, closer to category average of 130 chars.",
      "competitor_example": {
        "sku": "B0D6N5FZ29",
        "brand": "Liquid I.V.",
        "excerpt": "Liquid I.V. Sugarfree Hydration Multiplier..."
      },
      "guideline_citation": "Universal Guidelines, Page 2: Product Title - 'Include critical information: [Brand] + [product type] + [style] + [quantity/size]'",
      "compliance_status": "compliant"
    },
    {
      "priority": "high",
      "impact": "medium",
      "category": "bullets",
      "current": "Includes 6 Single Serve Powder Sticks of Gatorade Gatorlyte Rapid Rehydration Powder, each stick makes 16.9 (500ml) of Gatorlyte, Orange flavor",
      "suggested": "Rapid Rehydration Formula: 6 Single-Serve Powder Sticks with 5-electrolyte blend (490mg sodium); each stick makes 16.9oz (500ml) of Gatorlyte Orange flavor",
      "rationale": "Leading with benefit before format follows 72% of top performers' 'Benefit: Details' structure. Consolidating '5-electrolyte blend' and '490mg sodium' from bullet #3 creates stronger opening statement. Uses numerals and semicolons per Amazon guidelines.",
      "competitor_example": {
        "sku": "B0D5WRQZFX",
        "brand": "Hi-Lyte",
        "excerpt": "KETO ELECTROLYTE SUPPLEMENT – Keto K1000 electrolyte powder is a high potassium supplement designed to help with hydration..."
      },
      "guideline_citation": "Universal Guidelines, Page 5: Key Product Features - 'Highlight the five key features you want customers to consider'",
      "compliance_status": "compliant"
    },
    {
      "priority": "medium",
      "impact": "low",
      "category": "bullets",
      "current": "may contain Milk, soy, or wheat",
      "suggested": "May Contain Milk, Soy, or Wheat",
      "rationale": "Fixes compliance violation by capitalizing first letter. Minor issue but important for guideline adherence and professional appearance.",
      "competitor_example": {
        "sku": "B0D6N5FZ29",
        "brand": "Liquid I.V.",
        "excerpt": "All bullet points properly capitalized in top performers"
      },
      "guideline_citation": "Universal Guidelines, Page 5: Key Product Features - 'Begin each bullet point with a capital letter'",
      "compliance_status": "compliant"
    }
  ]
}
```

---

## Example 2: Liquid I.V. Sugarfree (B0D6N5FZ29)

### Input Context (Subset)

```
CURRENT SKU ANALYSIS
====================
Product ID: B0D6N5FZ29
Brand: Liquid I.V.
Category: Health & Household › Electrolyte Replacements
Current Search Rank: #5

Title:
------
Text: "Liquid I.V. Sugarfree Hydration Multiplier Lemon Lime & White Peach Variety – 26 Sticks with 3X the Electrolytes & 8 Essential Vitamins"
Length: 138 characters
Word Count: 22 words
Issues: None

Bullet Points: 6 total
---------------------------
Bullet #1: "3X the Electrolytes: Our Non-GMO electrolyte drink mix & Hydration Multiplier has 3x the electrolytes of the leading sports drink with zero sugar"
Bullet #2: "5 Essential Vitamins: Our hydration drink mix & powder packets contains 5 essential vitamins including Vitamins B3, B5, B6, B12, and Vitamin C"
Bullet #3: "Science-Backed Formula: Liquid I.V.'s electrolyte powder is made with an optimized ratio of electrolytes, clinically tested to hydrate faster and more efficiently than water alone"
Bullet #4: "Everyday Efficacy: We're on a mission to help you hydrate faster and feel better with our delicious, efficacious products"
Bullet #5: "Make Hydration a Habit: Our single-serving, Non-GMO electrolyte powder packets are easy to mix and easier to take with you anywhere for convenient, rapid hydration"
Bullet #6: "on-the-go products come in at least 40% less packaging than the leading sports drink based on serving size"

Description:
------------
Text: "Our sugar-free electrolyte powder contains 8 essential vitamins with 3x the electrolytes of the leading sports drink."
Length: 117 characters

Content Completeness Score: 65/100

COMPETITOR BENCHMARKS
=====================
Analyzed 135 competitors

Category Averages:
- Title Length: 129 chars
- Title Word Count: 22 words
- Bullet Count: 5
- Description Length: 486 chars

Your Position:
- Title: at average (52nd percentile)
- Bullets: above average (65th percentile)
- Completeness: 45th percentile

TOP PERFORMER INSIGHTS
======================
5 top-performing competitors show these patterns:
- 🏆 60% mention "Sugar Free" or "Zero Sugar"
- 🏆 100% specify serving count in title

COMPLIANCE VIOLATIONS
=====================
- ❌ [LOW] Bullet #6: Bullet point does not start with capital letter
  Reference: Universal Guidelines, Page 5: Key Product Features
```

### Expected Output (JSON)

```json
{
  "recommendations": [
    {
      "priority": "high",
      "impact": "medium",
      "category": "description",
      "current": "Our sugar-free electrolyte powder contains 8 essential vitamins with 3x the electrolytes of the leading sports drink.",
      "suggested": "Our sugar-free electrolyte powder contains 8 essential vitamins with 3x the electrolytes of the leading sports drink. Clinically tested hydration formula with optimal ratio of sodium, potassium, and glucose for rapid absorption. Convenient single-serve packets perfect for workouts, travel, or daily hydration.",
      "rationale": "Description is only 117 chars vs category average of 486 chars. Expanding description provides more product story and use cases. Added clinical validation and usage scenarios increase buyer confidence. Still maintains compliance with no promotional language.",
      "competitor_example": {
        "sku": "B0BGR4FTZS",
        "brand": "Gatorlyte",
        "excerpt": "Provides athletes with rapid rehydration and contains the following: 5-electrolyte blend, Lower sugar, & No artificial sweeteners or flavors. The key electrolyte in Gatorlyte, sodium, helps replace what is lost in sweat."
      },
      "guideline_citation": "Universal Guidelines, Page 6: Product Descriptions - 'Describe major product features and list size, used-for, style'",
      "compliance_status": "compliant"
    },
    {
      "priority": "medium",
      "impact": "low",
      "category": "bullets",
      "current": "on-the-go products come in at least 40% less packaging than the leading sports drink based on serving size",
      "suggested": "On-the-Go Products Come in at Least 40% Less Packaging Than the Leading Sports Drink Based on Serving Size",
      "rationale": "Fixes compliance violation by capitalizing first letter. This is a minor issue but important for maintaining professional appearance and guideline adherence.",
      "competitor_example": {
        "sku": "B0BGR4FTZS",
        "brand": "Gatorlyte",
        "excerpt": "All bullet points properly capitalized"
      },
      "guideline_citation": "Universal Guidelines, Page 5: Key Product Features - 'Begin each bullet point with a capital letter'",
      "compliance_status": "compliant"
    },
    {
      "priority": "low",
      "impact": "low",
      "category": "title",
      "current": "Liquid I.V. Sugarfree Hydration Multiplier Lemon Lime & White Peach Variety – 26 Sticks with 3X the Electrolytes & 8 Essential Vitamins",
      "suggested": "Liquid I.V. Sugarfree Hydration Multiplier Lemon Lime & White Peach Variety - 26 Sticks with 3X Electrolytes & 8 Essential Vitamins",
      "rationale": "Replace em dash (–) with standard hyphen (-) for consistency with Amazon guidelines. Title is already strong at 138 chars and 52nd percentile, this is a minor refinement.",
      "competitor_example": {
        "sku": "B0BGR4FTZS",
        "brand": "Gatorlyte",
        "excerpt": "Standard hyphens and commas used"
      },
      "guideline_citation": "Universal Guidelines, Page 2: Product Title - 'No special characters'",
      "compliance_status": "compliant"
    }
  ]
}
```

---

## Prompt Engineering Notes

### Key Strategies

1. **Comprehensive Context**: Provide all analysis data in structured format
   - Target SKU full content
   - Competitor benchmarks with averages
   - Top performer patterns with percentages
   - Compliance violations with guideline references

2. **Explicit Instructions**: Clear output format requirements
   - Exact JSON schema with field descriptions
   - Priority/impact level definitions
   - Competitor example structure
   - Compliance status verification

3. **Constraint Specification**:
   - Exactly 3 recommendations
   - Must include competitor references from actual data
   - Must cite specific Amazon guidelines
   - All suggestions must pass compliance

4. **Prioritization Logic**:
   - HIGH: Compliance violations OR >30% gap vs top performers
   - MEDIUM: 10-30% gap vs benchmarks
   - LOW: Minor optimizations, already near benchmark

5. **Quality Checks**:
   - Structured JSON output validation
   - Compliance verification of suggestions
   - Competitor reference accuracy
   - Guideline citation verification

### Fallback Strategy

When LLM API fails or returns invalid output:

1. **Retry Logic**: 2 attempts with exponential backoff (2s, 4s)
2. **Validation**: Check JSON structure and required fields
3. **Fallback**: Generate rule-based recommendations:
   - Title length < 40 → Add descriptive words
   - Bullet count < 5 → Add more feature bullets
   - Compliance violations → Fix specific issues

---

## API Configuration

**Model**: `gpt-4o` (production) or `gpt-4o-mini` (development)
**Temperature**: `0.7` (balanced creativity and consistency)
**Response Format**: `json_object` (enforces JSON output)
**Max Retries**: `2` (3 total attempts including initial)
**Timeout**: Default OpenAI timeout (~60s)

**Typical Performance**:
- Tokens used: 2000-3000 per request
- Response time: 5-15 seconds
- Cost: $0.01-0.02 per analysis (gpt-4o)

---

## Error Handling

### API Quota Exceeded (429)
```
Error code: 429 - insufficient_quota
```
**Handling**: Graceful fallback to rule-based recommendations

### Invalid JSON Response
```
JSONDecodeError: Expecting value
```
**Handling**: Retry up to 2x, then fallback

### Missing Required Fields
```
Validation failed: Missing fields ['suggested', 'rationale']
```
**Handling**: Filter out invalid recommendations, use valid ones

### Compliance Verification Failed
```
Suggestion contains 'FREE SHIPPING' - violates no promotional language rule
```
**Handling**: Mark as non-compliant, flag for review

---

## Testing the Prompt

To test the prompt system:

```bash
# Test with LLM client directly
python3 tools/utils/llm_client.py

# Generate full report with recommendations
python3 tools/generate_example_reports.py
```

**Expected Behavior**:
1. ✅ Loads data and analyzes target SKU
2. ✅ Identifies competitors and calculates benchmarks
3. ✅ Validates compliance and detects violations
4. ✅ Calls OpenAI API with formatted prompt
5. ✅ Parses JSON response and validates structure
6. ✅ Verifies suggestions pass compliance rules
7. ✅ Generates comprehensive Markdown report

**Fallback Behavior** (if API fails):
- Uses rule-based recommendation generator
- Still produces valid report structure
- Marks recommendations as "fallback" in metadata

---

## Prompt Optimization Tips

**To improve recommendation quality**:

1. Add more competitor examples in context
2. Include specific top performer excerpts
3. Provide clearer prioritization criteria
4. Add category-specific guidelines if available
5. Include historical performance data (future)

**To reduce token usage**:

1. Summarize guidelines instead of full text
2. Limit competitor examples to top 5
3. Use bullet points instead of full sentences
4. Remove redundant context

**To increase reliability**:

1. Use stricter JSON schema validation
2. Add few-shot examples in prompt
3. Implement confidence scoring
4. Add human-in-the-loop review for critical changes

---

**Framework**: WAT (Workflows, Agents, Tools)
**Assignment**: CommerceIQ Take-Home - Ally Skill Development
**Date**: 2026-01-24
