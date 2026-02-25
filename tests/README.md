# Evaluation Suite

Test suite for validating the Competitor Content Intelligence system.

## Files

- **`eval_set.json`** - Evaluation dataset with 5 test cases covering different scenarios
- **`run_eval.py`** - Evaluation runner script
- **`eval_results.json`** - Generated results from last run (created after running eval)

## Test Cases

### 1. B0BGR4FTZS - Mid Performer with Optimization Opportunities
- **Scenario**: Product with short title and low-severity compliance violation
- **Tests**: Title optimization, compliance detection, bullet restructuring
- **Expected**: 1 violation detected, 3 recommendations, title improvement suggested

### 2. B0D5WRQZFX - Top Performer Baseline
- **Scenario**: Rank #4 product with minimal issues
- **Tests**: System recognizes high-quality content
- **Expected**: 0 violations, 1-3 minor recommendations, high health score

### 3. B0DGHN493N - Mid Performer in Competitive Category
- **Scenario**: Moderate performance with improvement potential
- **Tests**: Description expansion, keyword optimization
- **Expected**: 0 violations, 2-3 recommendations

### 4. B07L46F4X3 - Data Quality Edge Case
- **Scenario**: Missing bullet points (empty field)
- **Tests**: Graceful handling of incomplete data
- **Expected**: Flags data quality issues, no system errors

### 5. B0D6N5FZ29 - Top Performer with Minor Issues
- **Scenario**: Rank #5 product with short description
- **Tests**: Description optimization while recognizing overall quality
- **Expected**: 1 violation, 2-3 recommendations, description improvement

## Running the Evaluation

### Quick Run

```bash
cd /Users/prathiv/pet_sku
python3 tests/run_eval.py
```

### Expected Output

The script will:
1. Load all 5 test cases from `eval_set.json`
2. Run full analysis pipeline for each SKU
3. Validate results against expected findings
4. Generate summary report
5. Save detailed results to `eval_results.json`

### Success Criteria

**System passes if**:
- ✅ 4/5 test cases pass (80% success rate)
- ✅ No system crashes or errors
- ✅ Compliance detection accurate
- ✅ Recommendations generated for all cases
- ✅ Missing data handled gracefully

### Sample Output

```
======================================================================
EVALUATION SUITE - Competitor Content Intelligence
======================================================================

Loaded 5 test cases
Coverage: {'top_performers': 2, 'mid_performers': 2, 'edge_cases': 1}

======================================================================
Test Case: Gatorlyte Powder Orange (B0BGR4FTZS)
Scenario: mid_performer_with_optimization_opportunities
======================================================================
📂 Loading SKU data...
🔍 Identifying competitors...
   Found 133 competitors
📊 Analyzing content...
   Title: 43 chars
   Bullets: 7
   Completeness: 100/100
✅ Validating compliance...
   Violations: 1
🤖 Generating recommendations...
   Generated 3 recommendations

🔬 Validating results...
   ✅ Compliance violations: 1 (expected: 1)
   ✅ Bullet count: 7
   ✅ Recommendations generated: 3
   ✅ All recommendations have required fields

✅ Test case PASSED

[... 4 more test cases ...]

======================================================================
EVALUATION SUMMARY
======================================================================

Total Test Cases: 5
  ✅ Passed:  4
  ⚠️  Partial: 1
  ❌ Failed:  0
  💥 Errors:  0

Success Rate: 4/5 (80%)

💾 Detailed results saved to: tests/eval_results.json

🎉 Evaluation PASSED (>=80% success rate)
```

## Validation Criteria

Each test case validates:

### System-Level
- ✅ No crashes or exceptions
- ✅ Handles missing data gracefully
- ✅ Analysis completes in <30s per SKU
- ✅ Token usage reasonable (<3000 tokens)

### Output Quality
- ✅ Recommendations are specific (not generic)
- ✅ Competitor references included
- ✅ Guideline citations accurate
- ✅ Suggestions pass compliance checks
- ✅ Required fields present (current, suggested, rationale, etc.)

### Accuracy
- ✅ Compliance violations detected correctly
- ✅ Metrics calculated accurately
- ✅ Top performers recognized
- ✅ Edge cases handled appropriately

## Interpreting Results

### Passed ✅
All validations successful. System working correctly for this scenario.

### Partial ⚠️
Some validations failed but core functionality works. May need investigation.

### Failed ❌
Multiple validations failed. Indicates system issue requiring attention.

### Error 💥
System crashed or threw exception. Critical issue needs immediate fix.

## Extending the Test Suite

To add new test cases:

1. Edit `eval_set.json`
2. Add new test case object with:
   - `sku`: Product ID
   - `test_scenario`: Description
   - `known_issues`: Array of expected problems
   - `expected_findings`: Expected metrics
   - `success_criteria`: Validation checks

3. Run eval: `python3 tests/run_eval.py`

## Continuous Integration

This test suite can be integrated into CI/CD:

```yaml
# Example: GitHub Actions
test:
  runs-on: ubuntu-latest
  steps:
    - name: Install dependencies
      run: pip install -r requirements.txt
    - name: Run evaluation
      run: python3 tests/run_eval.py
```

Exit code:
- `0` = Success (>=80% pass rate)
- `1` = Failure (< 80% pass rate)

---

**Framework**: WAT (Workflows, Agents, Tools)
**Version**: 1.0
**Last Updated**: 2026-01-25
