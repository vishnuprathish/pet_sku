"""
Generate Example Reports for Assignment Submission
Runs full analysis pipeline for sample SKUs and saves reports to examples/
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tools.utils.data_loader import SKUDataLoader
from tools.core.analyze_sku_content import SKUContentAnalyzer
from tools.core.compare_competitors import CompetitorComparator
from tools.core.validate_compliance import ComplianceValidator
from tools.generators.generate_recommendations import RecommendationGenerator
from tools.generators.generate_report import ReportGenerator


def generate_report_for_sku(sku_id: str, output_dir: str = 'examples'):
    """
    Run full analysis pipeline for a SKU and save report

    Args:
        sku_id: Product ID to analyze
        output_dir: Directory to save report (default: examples)
    """
    print(f"\n{'='*60}")
    print(f"Generating Report for SKU: {sku_id}")
    print(f"{'='*60}\n")

    # Load data
    print("📂 Loading data...")
    loader = SKUDataLoader('asin_data_filled.csv')
    loader.load_data()

    # Get target SKU
    print(f"🎯 Loading target SKU: {sku_id}")
    target = loader.get_sku_by_id(sku_id)
    if not target:
        print(f"❌ SKU {sku_id} not found!")
        return False

    print(f"   Title: {target['title'][:60]}...")
    print(f"   Brand: {target['retailer_brand_name']}")

    # Get competitors
    print(f"🔍 Identifying competitors...")
    competitors = loader.get_competitors_by_category(sku_id)
    print(f"   Found {len(competitors)} competitors in category")

    # Analyze target SKU
    print(f"📊 Analyzing target SKU content...")
    analyzer = SKUContentAnalyzer(target)
    analysis = analyzer.analyze()
    print(f"   Completeness Score: {analysis['content_completeness']['score']}/100")

    # Compare with competitors
    print(f"⚖️  Comparing with competitors...")
    comparator = CompetitorComparator(target, competitors)
    comparison = comparator.compare()
    print(f"   Top performers analyzed: {comparison['top_performer_patterns']['count']}")

    # Validate compliance
    print(f"✅ Validating compliance...")
    validator = ComplianceValidator(target)
    compliance = validator.validate_all()
    print(f"   Violations: {compliance['total_violations']}")

    # Generate recommendations
    print(f"🤖 Generating AI recommendations (calling GPT-4)...")
    rec_gen = RecommendationGenerator(analysis, comparison, compliance)
    result = rec_gen.generate(num_recommendations=3)

    if not result['success']:
        print(f"❌ Recommendation generation failed: {result.get('error', 'Unknown error')}")
        print(f"   Using fallback recommendations...")
        recommendations = result.get('fallback_recommendations', [])
    else:
        recommendations = result['recommendations']
        print(f"   Generated {len(recommendations)} recommendations")
        print(f"   Tokens used: {result['metadata'].get('tokens_used', 'N/A')}")

    # Generate report
    print(f"📝 Creating Markdown report...")
    report_gen = ReportGenerator(analysis, comparison, compliance, recommendations)

    # Save to examples directory
    os.makedirs(output_dir, exist_ok=True)
    output_path = f"{output_dir}/{sku_id}_report.md"
    success = report_gen.save_report(output_path)

    if success:
        print(f"\n✅ Report saved: {output_path}")
        return True
    else:
        print(f"\n❌ Failed to save report")
        return False


def main():
    """Generate example reports for assignment submission"""

    print("\n" + "="*60)
    print("EXAMPLE REPORT GENERATION")
    print("CommerceIQ Assignment - Competitor Content Intelligence")
    print("="*60)

    # Example SKUs from the data
    example_skus = [
        'B0BGR4FTZS',  # Gatorlyte Powder Orange
        'B0D6N5FZ29',  # Liquid I.V. Sugarfree
    ]

    results = []
    for sku_id in example_skus:
        try:
            success = generate_report_for_sku(sku_id)
            results.append((sku_id, success))
        except Exception as e:
            print(f"\n❌ Error generating report for {sku_id}: {e}")
            import traceback
            traceback.print_exc()
            results.append((sku_id, False))

    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for sku_id, success in results:
        status = "✅ Success" if success else "❌ Failed"
        print(f"{status} - {sku_id}")

    successful = sum(1 for _, success in results if success)
    print(f"\n{successful}/{len(results)} reports generated successfully")
    print("\nReports saved to: examples/")
    print("="*60)


if __name__ == "__main__":
    main()
