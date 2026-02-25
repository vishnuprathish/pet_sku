"""
Evaluation Script - Run test cases from eval_set.json
Validates the Competitor Content Intelligence system against known test scenarios
"""

import sys
import os
import json

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tools.utils.data_loader import SKUDataLoader
from tools.core.analyze_sku_content import SKUContentAnalyzer
from tools.core.compare_competitors import CompetitorComparator
from tools.core.validate_compliance import ComplianceValidator
from tools.generators.generate_recommendations import RecommendationGenerator


def load_eval_set():
    """Load evaluation dataset"""
    eval_path = os.path.join(os.path.dirname(__file__), 'eval_set.json')
    with open(eval_path, 'r') as f:
        return json.load(f)


def run_single_test(test_case, loader):
    """Run analysis for a single test case"""
    sku_id = test_case['sku']
    print(f"\n{'='*70}")
    print(f"Test Case: {test_case['name']} ({sku_id})")
    print(f"Scenario: {test_case['test_scenario']}")
    print(f"{'='*70}")

    results = {
        'sku': sku_id,
        'test_scenario': test_case['test_scenario'],
        'status': 'pending',
        'errors': [],
        'findings': {},
        'validations': {}
    }

    try:
        # Load SKU
        print(f"📂 Loading SKU data...")
        target = loader.get_sku_by_id(sku_id)
        if not target:
            results['status'] = 'failed'
            results['errors'].append(f"SKU {sku_id} not found")
            return results

        # Get competitors
        print(f"🔍 Identifying competitors...")
        competitors = loader.get_competitors_by_category(sku_id)
        print(f"   Found {len(competitors)} competitors")

        # Analyze
        print(f"📊 Analyzing content...")
        analyzer = SKUContentAnalyzer(target)
        analysis = analyzer.analyze()

        results['findings']['title_length'] = analysis['title_metrics']['length']
        results['findings']['bullet_count'] = analysis['bullet_metrics']['count']
        results['findings']['completeness_score'] = analysis['content_completeness']['score']

        print(f"   Title: {analysis['title_metrics']['length']} chars")
        print(f"   Bullets: {analysis['bullet_metrics']['count']}")
        print(f"   Completeness: {analysis['content_completeness']['score']}/100")

        # Compare
        print(f"⚖️  Comparing with competitors...")
        comparator = CompetitorComparator(target, competitors)
        comparison = comparator.compare()

        # Validate compliance
        print(f"✅ Validating compliance...")
        validator = ComplianceValidator(target)
        compliance = validator.validate_all()

        results['findings']['compliance_violations'] = compliance['total_violations']
        print(f"   Violations: {compliance['total_violations']}")

        # Generate recommendations
        print(f"🤖 Generating recommendations...")
        rec_gen = RecommendationGenerator(analysis, comparison, compliance)
        rec_result = rec_gen.generate(num_recommendations=3)

        if rec_result['success']:
            recommendations = rec_result['recommendations']
            print(f"   Generated {len(recommendations)} recommendations")
        else:
            recommendations = rec_result.get('fallback_recommendations', [])
            print(f"   Using fallback: {len(recommendations)} recommendations")

        results['findings']['recommendations_count'] = len(recommendations)
        results['findings']['recommendations'] = recommendations

        # Validate against expected findings
        print(f"\n🔬 Validating results...")
        expected = test_case['expected_findings']

        # Check compliance detection
        if 'compliance_violations' in expected:
            expected_violations = expected['compliance_violations']
            actual_violations = results['findings']['compliance_violations']
            match = expected_violations == actual_violations
            results['validations']['compliance_detection'] = match

            if match:
                print(f"   ✅ Compliance violations: {actual_violations} (expected: {expected_violations})")
            else:
                print(f"   ⚠️  Compliance violations: {actual_violations} (expected: {expected_violations})")

        # Check bullet count
        if 'bullet_count' in expected:
            expected_bullets = expected['bullet_count']
            actual_bullets = results['findings']['bullet_count']
            match = expected_bullets == actual_bullets
            results['validations']['bullet_count'] = match

            if match:
                print(f"   ✅ Bullet count: {actual_bullets}")
            else:
                print(f"   ℹ️  Bullet count: {actual_bullets} (expected: {expected_bullets})")

        # Check recommendations generated
        has_recommendations = len(recommendations) > 0
        results['validations']['recommendations_generated'] = has_recommendations

        if has_recommendations:
            print(f"   ✅ Recommendations generated: {len(recommendations)}")

            # Check if recommendations have required fields
            all_valid = all(
                'category' in rec and
                'current' in rec and
                'suggested' in rec and
                'rationale' in rec and
                'guideline_citation' in rec
                for rec in recommendations
            )
            results['validations']['recommendations_structure'] = all_valid

            if all_valid:
                print(f"   ✅ All recommendations have required fields")
            else:
                print(f"   ⚠️  Some recommendations missing required fields")
        else:
            print(f"   ❌ No recommendations generated")

        # Overall status
        validation_results = list(results['validations'].values())
        if all(validation_results):
            results['status'] = 'passed'
            print(f"\n✅ Test case PASSED")
        elif any(validation_results):
            results['status'] = 'partial'
            print(f"\n⚠️  Test case PARTIALLY PASSED")
        else:
            results['status'] = 'failed'
            print(f"\n❌ Test case FAILED")

    except Exception as e:
        results['status'] = 'error'
        results['errors'].append(str(e))
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

    return results


def run_eval():
    """Run full evaluation suite"""
    print("\n" + "="*70)
    print("EVALUATION SUITE - Competitor Content Intelligence")
    print("="*70)

    # Load eval set
    eval_data = load_eval_set()
    print(f"\nLoaded {len(eval_data['test_cases'])} test cases")
    print(f"Coverage: {eval_data['metrics']['coverage']}")

    # Load data
    print(f"\n📂 Loading dataset...")
    loader = SKUDataLoader('asin_data_filled.csv')
    loader.load_data()
    print(f"   Loaded {len(loader.df)} SKUs")

    # Run tests
    results = []
    for test_case in eval_data['test_cases']:
        result = run_single_test(test_case, loader)
        results.append(result)

    # Summary
    print("\n" + "="*70)
    print("EVALUATION SUMMARY")
    print("="*70)

    passed = sum(1 for r in results if r['status'] == 'passed')
    partial = sum(1 for r in results if r['status'] == 'partial')
    failed = sum(1 for r in results if r['status'] == 'failed')
    errors = sum(1 for r in results if r['status'] == 'error')

    print(f"\nTotal Test Cases: {len(results)}")
    print(f"  ✅ Passed:  {passed}")
    print(f"  ⚠️  Partial: {partial}")
    print(f"  ❌ Failed:  {failed}")
    print(f"  💥 Errors:  {errors}")

    print(f"\nSuccess Rate: {passed}/{len(results)} ({100*passed/len(results):.0f}%)")

    # Detailed results
    print(f"\n{'='*70}")
    print("DETAILED RESULTS")
    print(f"{'='*70}")

    for result in results:
        status_emoji = {
            'passed': '✅',
            'partial': '⚠️',
            'failed': '❌',
            'error': '💥'
        }.get(result['status'], '❓')

        print(f"\n{status_emoji} {result['sku']} - {result['test_scenario']}")
        print(f"   Status: {result['status'].upper()}")

        if result['findings']:
            print(f"   Findings:")
            for key, value in result['findings'].items():
                if key != 'recommendations':  # Skip full recommendations in summary
                    print(f"     - {key}: {value}")

        if result['validations']:
            print(f"   Validations:")
            for key, value in result['validations'].items():
                icon = '✅' if value else '❌'
                print(f"     {icon} {key}")

        if result['errors']:
            print(f"   Errors:")
            for error in result['errors']:
                print(f"     - {error}")

    # Save results
    output_file = 'tests/eval_results.json'
    with open(output_file, 'w') as f:
        json.dump({
            'eval_set_version': eval_data['version'],
            'timestamp': str(__import__('datetime').datetime.now()),
            'summary': {
                'total': len(results),
                'passed': passed,
                'partial': partial,
                'failed': failed,
                'errors': errors,
                'success_rate': f"{100*passed/len(results):.0f}%"
            },
            'results': results
        }, f, indent=2)

    print(f"\n💾 Detailed results saved to: {output_file}")
    print("="*70)

    return passed, len(results)


if __name__ == "__main__":
    passed, total = run_eval()

    # Exit code based on success threshold (4/5 = 80%)
    threshold = 0.8
    if passed / total >= threshold:
        print(f"\n🎉 Evaluation PASSED (>={threshold*100:.0f}% success rate)")
        sys.exit(0)
    else:
        print(f"\n⚠️  Evaluation did not meet threshold (>={threshold*100:.0f}% success rate)")
        sys.exit(1)
