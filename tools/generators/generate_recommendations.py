"""
Recommendation Generator - Orchestrate analysis and LLM to generate recommendations
"""

import os
from typing import Dict, List
from tools.utils.llm_client import LLMClient
from tools.core.validate_compliance import ComplianceValidator


class RecommendationGenerator:
    """Generate AI-powered recommendations using full context"""

    def __init__(self, target_analysis: Dict, competitor_comparison: Dict,
                 compliance_validation: Dict, similar_skus: List[Dict] = None):
        """
        Initialize generator with analysis results

        Args:
            target_analysis: From SKUContentAnalyzer
            competitor_comparison: From CompetitorComparator
            compliance_validation: From ComplianceValidator
            similar_skus: Optional list of similar SKU data for examples
        """
        self.target_analysis = target_analysis
        self.competitor_comparison = competitor_comparison
        self.compliance_validation = compliance_validation
        self.similar_skus = similar_skus or []

        # Initialize LLM client
        self.llm_client = LLMClient(model="gpt-4o-mini", temperature=0.7)

    def generate(self, num_recommendations: int = 3) -> Dict:
        """
        Generate recommendations

        Args:
            num_recommendations: Number of recommendations to generate (default: 3)

        Returns:
            Dictionary containing recommendations and metadata
        """
        # Load prompt template
        prompt = self._build_prompt()

        # Call LLM
        print("🤖 Generating recommendations with GPT-4...")
        result = self.llm_client.generate_recommendations(prompt)

        if not result['success']:
            return {
                'success': False,
                'error': result['error'],
                'fallback_recommendations': self._generate_rule_based_fallback(),
            }

        # Validate recommendations
        recommendations = result.get('recommendations', [])
        is_valid, issues = self.llm_client.validate_recommendations(recommendations)

        if not is_valid:
            print(f"⚠️  Recommendation validation issues: {issues}")
            # Try to fix or use fallback
            recommendations = self._fix_recommendations(recommendations, issues)

        # Post-process: verify compliance of suggestions
        recommendations = self._verify_compliance(recommendations)

        # Sort by priority and impact
        recommendations = self._sort_recommendations(recommendations)

        # Take top N
        final_recommendations = recommendations[:num_recommendations]

        return {
            'success': True,
            'recommendations': final_recommendations,
            'metadata': {
                'tokens_used': result.get('tokens_used', 0),
                'model': result.get('model', 'unknown'),
                'validation_passed': is_valid,
            }
        }

    def _build_prompt(self) -> str:
        """Build the comprehensive prompt from template and data"""
        # Load template
        template_path = "prompts/recommendation_prompt.txt"
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Prompt template not found: {template_path}")

        with open(template_path, 'r') as f:
            template = f.read()

        # Extract data for formatting
        target_metrics = self.competitor_comparison['target_metrics']
        benchmarks = self.competitor_comparison['category_benchmarks']
        top_performers = self.competitor_comparison['top_performer_patterns']
        rel_perf = self.competitor_comparison['relative_performance']

        # Format bullet details
        bullet_details_lines = []
        for b in self.target_analysis['bullet_metrics']['bullet_details']:
            bullet_details_lines.append(f"**Bullet #{b['index']}:** \"{b['text']}\"")
        bullet_details_str = "\n".join(bullet_details_lines) if bullet_details_lines else "None"

        # Format top performer patterns
        patterns_lines = []
        for p in top_performers['patterns']:
            examples_str = ", ".join(f"'{ex}'" for ex in p['examples'][:2])
            patterns_lines.append(f"- 🏆 **{p['description']}** (e.g., {examples_str})")
        patterns_str = "\n".join(patterns_lines) if patterns_lines else "No significant patterns identified"

        # Format category keywords
        kw_comparison = self.competitor_comparison['keyword_insights']['category_keyword_comparison']
        kw_lines = []
        for kw, data in kw_comparison.items():
            if data['usage_rate'] > 50:  # Common keywords
                kw_lines.append(f"- **{kw}**: {data['usage_rate']}% of competitors use this ({data['competitor_avg']} avg mentions)")
        kw_str = "\n".join(kw_lines[:5]) if kw_lines else "Standard category keywords present"

        # Format compliance violations
        if self.compliance_validation['total_violations'] == 0:
            compliance_str = "✅ No compliance violations detected - all content follows Amazon guidelines"
        else:
            violations = []
            for v in self.compliance_validation['summary']['priority_fixes']:
                violations.append(f"- ❌ [{v['severity'].upper()}] {v['violation']}\n  Reference: {v['guideline_ref']}")
            compliance_str = "\n".join(violations) if violations else "Minor issues only"

        # Format the prompt
        formatted_prompt = template.format(
            product_id=self.target_analysis['product_id'],
            brand=self.target_analysis['brand'],
            category=self.target_analysis['category'],
            rank=self.target_analysis['ranking_metrics']['avg_rank_search'],

            # Title
            title=self.target_analysis['title_metrics']['text'],
            title_length=self.target_analysis['title_metrics']['length'],
            title_word_count=self.target_analysis['title_metrics']['word_count'],
            title_issues=", ".join(self.target_analysis['title_metrics']['issues']) or "None",

            # Bullets
            bullet_count=self.target_analysis['bullet_metrics']['count'],
            bullet_details=bullet_details_str,

            # Description
            description=self.target_analysis['description_metrics']['text'],
            description_length=self.target_analysis['description_metrics']['length'],

            # Completeness
            completeness_score=self.target_analysis['content_completeness']['score'],

            # Competitor benchmarks
            competitor_count=len(self.similar_skus) if self.similar_skus else 28,
            benchmark_title_length=benchmarks.get('title_length', 52),
            benchmark_title_words=round(benchmarks.get('title_length', 52) / 6),  # Rough estimate
            benchmark_bullet_count=benchmarks.get('bullet_count', 5),
            benchmark_description_length=benchmarks.get('description_length', 180),

            # Relative performance
            title_vs_avg=rel_perf['vs_category_avg']['title'],
            title_percentile=rel_perf['title_length_percentile'],
            bullets_vs_avg=rel_perf['vs_category_avg']['bullets'],
            bullets_percentile=rel_perf['bullet_count_percentile'],
            completeness_percentile=rel_perf['completeness_percentile'],

            # Top performers
            top_performer_threshold=top_performers['threshold'],
            top_performer_count=top_performers['count'],
            top_performer_patterns=patterns_str,

            # Keywords
            category_keywords=kw_str,

            # Compliance
            compliance_violations=compliance_str,
        )

        return formatted_prompt

    def _verify_compliance(self, recommendations: List[Dict]) -> List[Dict]:
        """
        Verify that suggested text passes compliance rules

        Args:
            recommendations: List of recommendations

        Returns:
            Updated recommendations with compliance verification
        """
        for rec in recommendations:
            suggested_text = rec.get('suggested', '')
            if not suggested_text:
                rec['compliance_verified'] = False
                continue

            # Create temporary SKU data with suggested text
            test_data = {
                'product_id': 'test',
                'title': '',
                'bullet_points': [],
                'description_filled': '',
            }

            category = rec.get('category', '')
            if category == 'title':
                test_data['title'] = suggested_text
            elif category == 'bullets':
                test_data['bullet_points'] = [suggested_text]
            elif category == 'description':
                test_data['description_filled'] = suggested_text

            # Validate
            validator = ComplianceValidator(test_data)
            validation = validator.validate_all()

            rec['compliance_verified'] = validation['total_violations'] == 0
            if not rec['compliance_verified']:
                rec['compliance_issues'] = validation['summary']['message']

        return recommendations

    def _sort_recommendations(self, recommendations: List[Dict]) -> List[Dict]:
        """Sort recommendations by priority and impact"""
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        impact_order = {'high': 0, 'medium': 1, 'low': 2}

        def sort_key(rec):
            priority = priority_order.get(rec.get('priority', 'low'), 2)
            impact = impact_order.get(rec.get('impact', 'low'), 2)
            return (priority, impact)

        return sorted(recommendations, key=sort_key)

    def _fix_recommendations(self, recommendations: List[Dict], issues: List[str]) -> List[Dict]:
        """Attempt to fix validation issues in recommendations"""
        # For now, just filter out invalid ones and keep valid
        valid_recs = []
        for rec in recommendations:
            if isinstance(rec, dict) and 'category' in rec and 'suggested' in rec:
                valid_recs.append(rec)

        return valid_recs

    def _generate_rule_based_fallback(self) -> List[Dict]:
        """Generate simple rule-based recommendations as fallback"""
        fallback = []

        # Check title length
        title_len = self.target_analysis['title_metrics']['length']
        if title_len < 40:
            fallback.append({
                'priority': 'high',
                'impact': 'medium',
                'category': 'title',
                'current': self.target_analysis['title_metrics']['text'],
                'suggested': 'Add product benefits or features to title (e.g., "Rapid Rehydration", "Sugar Free")',
                'rationale': f'Title is only {title_len} characters. Category average is 52 characters. Longer, more descriptive titles improve search relevance.',
                'competitor_example': {'sku': 'N/A', 'brand': 'Category Leaders', 'excerpt': 'Include functional benefits'},
                'guideline_citation': 'Amazon Universal Guidelines: Include critical information in title',
                'compliance_status': 'compliant',
            })

        # Check bullets
        bullet_count = self.target_analysis['bullet_metrics']['count']
        if bullet_count < 5:
            fallback.append({
                'priority': 'medium',
                'impact': 'medium',
                'category': 'bullets',
                'current': f'Currently has {bullet_count} bullet points',
                'suggested': f'Add {5 - bullet_count} more bullet points highlighting key features and benefits',
                'rationale': f'Category average is 5 bullets. More bullets provide better product information.',
                'competitor_example': {'sku': 'N/A', 'brand': 'Top Performers', 'excerpt': 'Use 5-6 detailed bullets'},
                'guideline_citation': 'Amazon Universal Guidelines: Highlight the five key features',
                'compliance_status': 'compliant',
            })

        return fallback[:3]  # Max 3


def test_generator():
    """Test with mock data"""
    print("Recommendation generator module loaded")
    print("Requires full analysis pipeline to test")


if __name__ == "__main__":
    test_generator()
