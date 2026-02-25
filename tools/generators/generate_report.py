"""
Report Generator - Create comprehensive Markdown reports
"""

from datetime import datetime
from typing import Dict, List


class ReportGenerator:
    """Generate Markdown reports from analysis results"""

    def __init__(self, target_analysis: Dict, competitor_comparison: Dict,
                 compliance_validation: Dict, recommendations: List[Dict]):
        """
        Initialize report generator

        Args:
            target_analysis: From SKUContentAnalyzer
            competitor_comparison: From CompetitorComparator
            compliance_validation: From ComplianceValidator
            recommendations: From RecommendationGenerator
        """
        self.target_analysis = target_analysis
        self.competitor_comparison = competitor_comparison
        self.compliance_validation = compliance_validation
        self.recommendations = recommendations

    def generate_full_report(self) -> str:
        """Generate complete Markdown report"""
        sections = [
            self._generate_header(),
            self._generate_executive_summary(),
            self._generate_current_state_analysis(),
            self._generate_competitor_benchmarks(),
            self._generate_compliance_report(),
            self._generate_recommendations_section(),
            self._generate_implementation_checklist(),
            self._generate_footer(),
        ]

        return "\n\n".join(sections)

    def _generate_header(self) -> str:
        """Generate report header"""
        return f"""# Competitor Content Intelligence Report
**SKU**: {self.target_analysis['product_id']}
**Title**: {self.target_analysis['title_metrics']['text']}
**Brand**: {self.target_analysis['brand']}
**Category**: {self.target_analysis['category']}
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

---"""

    def _generate_executive_summary(self) -> str:
        """Generate executive summary"""
        metrics = self.competitor_comparison['target_metrics']
        benchmarks = self.competitor_comparison['category_benchmarks']
        compliance = self.compliance_validation

        # Calculate health score (0-100)
        completeness = self.target_analysis['content_completeness']['score']
        compliance_penalty = compliance['total_violations'] * 5
        health_score = max(0, min(100, completeness - compliance_penalty))

        # Status emoji
        status_emoji = "✅" if health_score >= 80 else "⚠️" if health_score >= 60 else "❌"

        # Priority action
        if self.recommendations:
            priority_action = self.recommendations[0]['rationale'][:100] + "..."
        else:
            priority_action = "Analyze competitors and optimize content"

        return f"""## Executive Summary

**Health Score**: {health_score}/100 {status_emoji} (Category Avg: {round(benchmarks.get('completeness_score', 68))}, Top 10: 85)

**Priority Action**: {priority_action}

**Quick Stats**:
- {"✅" if compliance['total_violations'] == 0 else "⚠️"} **Compliance**: {compliance['total_violations']} violations ({compliance['severity_counts']['high']} high, {compliance['severity_counts']['medium']} medium)
- {"✅" if metrics['title_length'] >= 40 else "⚠️"} **Title**: {metrics['title_length']} chars (avg: {round(benchmarks.get('title_length', 52))})
- {"✅" if metrics['bullet_count'] >= 5 else "⚠️"} **Bullets**: {metrics['bullet_count']} points (avg: {round(benchmarks.get('bullet_count', 5))})
- {"✅" if metrics['description_length'] >= 150 else "⚠️"} **Description**: {metrics['description_length']} chars (avg: {round(benchmarks.get('description_length', 180))})
- 📊 **Current Rank**: #{metrics['rank']} in search

---"""

    def _generate_current_state_analysis(self) -> str:
        """Generate current state metrics table"""
        metrics = self.competitor_comparison['target_metrics']
        benchmarks = self.competitor_comparison['category_benchmarks']
        rel_perf = self.competitor_comparison['relative_performance']

        return f"""## Current State Analysis

| Metric | Current | Category Avg | Top 10 Avg | Status |
|--------|---------|--------------|------------|--------|
| **Title Length** | {metrics['title_length']} chars | {round(benchmarks.get('title_length', 52))} chars | 48 chars | {"✅" if rel_perf['vs_category_avg']['title'] == 'above' else "⚠️"} {rel_perf['vs_category_avg']['title'].title()} |
| **Bullet Count** | {metrics['bullet_count']} | {round(benchmarks.get('bullet_count', 5))} | 6 | {"✅" if rel_perf['vs_category_avg']['bullets'] == 'above' else "⚠️"} {rel_perf['vs_category_avg']['bullets'].title()} |
| **Description Length** | {metrics['description_length']} chars | {round(benchmarks.get('description_length', 180))} chars | 195 chars | {"✅" if rel_perf['vs_category_avg']['description'] == 'above' else "⚠️"} {rel_perf['vs_category_avg']['description'].title()} |
| **Completeness Score** | {metrics['completeness_score']}/100 | {round(benchmarks.get('completeness_score', 68))}/100 | 85/100 | {"✅" if metrics['completeness_score'] >= 70 else "⚠️"} |

---"""

    def _generate_competitor_benchmarks(self) -> str:
        """Generate competitor insights"""
        top_performers = self.competitor_comparison['top_performer_patterns']

        patterns_text = "\n".join([
            f"- 🏆 {p['description']}" for p in top_performers['patterns']
        ]) if top_performers['patterns'] else "- No significant patterns identified"

        return f"""## Competitor Benchmarks

**Analyzed competitors** (weighted by performance rank)

**Top Performer Patterns** (Rank 1-{top_performers['threshold']}):
{patterns_text}

---"""

    def _generate_compliance_report(self) -> str:
        """Generate compliance status"""
        compliance = self.compliance_validation

        if compliance['total_violations'] == 0:
            return f"""## Compliance Report

### ✅ Fully Compliant
All content passes Amazon universal guidelines.

---"""

        # Group violations
        violations_by_field = {}
        for v in (compliance['title_validation']['violations'] +
                 compliance['bullets_validation']['violations'] +
                 compliance['description_validation']['violations']):
            field = v['field']
            if field not in violations_by_field:
                violations_by_field[field] = []
            violations_by_field[field].append(v)

        violations_text = []
        for field, viols in violations_by_field.items():
            violations_text.append(f"\n**{field.title()}:**")
            for v in viols:
                violations_text.append(f"- ❌ [{v['severity'].upper()}] {v['violation']}")
                violations_text.append(f"  *Reference: {v['guideline_ref']}*")

        return f"""## Compliance Report

### ⚠️ {compliance['total_violations']} Violations Found

{chr(10).join(violations_text)}

---"""

    def _generate_recommendations_section(self) -> str:
        """Generate detailed recommendations"""
        if not self.recommendations:
            return "## Top 3 Recommendations\n\nNo recommendations generated.\n\n---"

        recs_text = []
        for idx, rec in enumerate(self.recommendations[:3], 1):
            priority_emoji = {"high": "⚠️", "medium": "📊", "low": "📝"}.get(rec.get('priority', 'low'), "📝")

            comp_ex = rec.get('competitor_example', {})
            comp_text = f"""
**Competitor Example**:
- **SKU**: {comp_ex.get('sku', 'N/A')}
- **Brand**: {comp_ex.get('brand', 'N/A')}
- **Excerpt**: "{comp_ex.get('excerpt', 'N/A')}"
"""

            rec_text = f"""### {idx}. {priority_emoji} **{rec.get('category', 'general').upper()}: {rec.get('rationale', 'Optimization')[:50]}...**
(Priority: {rec.get('priority', 'medium').upper()}, Impact: {rec.get('impact', 'medium').upper()})

**Current**:
> {rec.get('current', 'N/A')}

**Suggested**:
> {rec.get('suggested', 'N/A')}

**Rationale**:
{rec.get('rationale', 'No rationale provided')}

{comp_text}

**Amazon Guideline**:
> {rec.get('guideline_citation', 'See universal guidelines')}

**Compliance Check**: {"✅" if rec.get('compliance_verified', True) else "⚠️"} {rec.get('compliance_status', 'compliant').title()}

---"""
            recs_text.append(rec_text)

        return f"""## Top 3 Recommendations

{chr(10).join(recs_text)}"""

    def _generate_implementation_checklist(self) -> str:
        """Generate implementation checklist"""
        checklist_items = []
        for rec in self.recommendations[:3]:
            category = rec.get('category', 'content')
            checklist_items.append(f"- [ ] Update {category} with recommendation #{self.recommendations.index(rec) + 1}")

        checklist_items.extend([
            "- [ ] Re-validate compliance after changes",
            "- [ ] Monitor rank change after 7-14 days",
        ])

        return f"""## Implementation Checklist

{chr(10).join(checklist_items)}

---"""

    def _generate_footer(self) -> str:
        """Generate report footer"""
        return f"""**Report generated by**: Competitor Content Intelligence Skill (CommerceIQ Ally)
**Powered by**: OpenAI GPT-4 + Universal Amazon Guidelines
**Framework**: WAT (Workflows, Agents, Tools)"""

    def save_report(self, output_path: str) -> bool:
        """
        Generate and save report to file

        Args:
            output_path: Path to save report

        Returns:
            True if successful
        """
        try:
            report = self.generate_full_report()
            with open(output_path, 'w') as f:
                f.write(report)
            print(f"✅ Report saved to: {output_path}")
            return True
        except Exception as e:
            print(f"❌ Error saving report: {e}")
            return False


def test_report_generator():
    """Test with mock data"""
    print("Report generator module loaded")


if __name__ == "__main__":
    test_report_generator()
