"""
Competitor Comparison - Aggregate and analyze competitor patterns
"""

import numpy as np
from typing import Dict, List, Tuple
from collections import Counter
from tools.core.analyze_sku_content import SKUContentAnalyzer


class CompetitorComparator:
    """Compare target SKU against competitors with rank weighting"""

    def __init__(self, target_sku: Dict, competitors: List[Dict], top_performer_threshold: int = 10):
        """
        Initialize comparator

        Args:
            target_sku: Target SKU dictionary
            competitors: List of competitor SKU dictionaries
            top_performer_threshold: Rank threshold for "top performers" (default: 10)
        """
        self.target_sku = target_sku
        self.competitors = competitors
        self.top_performer_threshold = top_performer_threshold

        # Analyze target
        self.target_analysis = SKUContentAnalyzer(target_sku).analyze()

        # Analyze all competitors
        self.competitor_analyses = [
            SKUContentAnalyzer(comp).analyze() for comp in competitors
        ]

    def compare(self) -> Dict:
        """
        Run full comparison analysis

        Returns:
            Dictionary containing comparison results
        """
        return {
            'target_metrics': self._get_target_summary(),
            'category_benchmarks': self._calculate_category_benchmarks(),
            'top_performer_patterns': self._analyze_top_performers(),
            'keyword_insights': self._compare_keywords(),
            'content_gaps': self._identify_content_gaps(),
            'relative_performance': self._calculate_relative_performance(),
        }

    def _get_target_summary(self) -> Dict:
        """Get summary of target SKU metrics"""
        return {
            'product_id': self.target_analysis['product_id'],
            'brand': self.target_analysis['brand'],
            'title_length': self.target_analysis['title_metrics']['length'],
            'bullet_count': self.target_analysis['bullet_metrics']['count'],
            'description_length': self.target_analysis['description_metrics']['length'],
            'completeness_score': self.target_analysis['content_completeness']['score'],
            'rank': self.target_analysis['ranking_metrics']['avg_rank_search'],
        }

    def _calculate_rank_weight(self, rank: float) -> float:
        """
        Calculate weight based on rank (lower rank = higher weight)

        Args:
            rank: Search rank (lower is better)

        Returns:
            Weight factor
        """
        if rank >= 9999:  # Missing/poor rank
            return 0.1

        # Base weight: 1/rank
        base_weight = 1.0 / max(rank, 1)

        # Bonus for top performers
        if rank <= self.top_performer_threshold:
            base_weight *= 2.0

        return base_weight

    def _calculate_category_benchmarks(self) -> Dict:
        """Calculate weighted average benchmarks across all competitors"""
        if not self.competitor_analyses:
            return {}

        # Collect metrics with weights
        weighted_metrics = {
            'title_length': [],
            'title_word_count': [],
            'bullet_count': [],
            'avg_bullet_length': [],
            'description_length': [],
            'completeness_score': [],
        }

        for comp in self.competitor_analyses:
            rank = comp['ranking_metrics']['avg_rank_search']
            weight = self._calculate_rank_weight(rank)

            weighted_metrics['title_length'].append(
                (comp['title_metrics']['length'], weight)
            )
            weighted_metrics['title_word_count'].append(
                (comp['title_metrics']['word_count'], weight)
            )
            weighted_metrics['bullet_count'].append(
                (comp['bullet_metrics']['count'], weight)
            )
            weighted_metrics['avg_bullet_length'].append(
                (comp['bullet_metrics']['avg_length'], weight)
            )
            weighted_metrics['description_length'].append(
                (comp['description_metrics']['length'], weight)
            )
            weighted_metrics['completeness_score'].append(
                (comp['content_completeness']['score'], weight)
            )

        # Calculate weighted averages
        benchmarks = {}
        for metric, values in weighted_metrics.items():
            if values:
                weighted_sum = sum(v * w for v, w in values)
                weight_sum = sum(w for _, w in values)
                benchmarks[metric] = round(weighted_sum / weight_sum, 1) if weight_sum > 0 else 0
            else:
                benchmarks[metric] = 0

        return benchmarks

    def _analyze_top_performers(self) -> Dict:
        """Analyze patterns among top-performing competitors"""
        top_performers = [
            comp for comp in self.competitor_analyses
            if comp['ranking_metrics']['avg_rank_search'] <= self.top_performer_threshold
        ]

        if not top_performers:
            return {
                'count': 0,
                'patterns': [],
                'avg_metrics': {},
            }

        # Calculate averages for top performers
        avg_metrics = {
            'title_length': np.mean([c['title_metrics']['length'] for c in top_performers]),
            'bullet_count': np.mean([c['bullet_metrics']['count'] for c in top_performers]),
            'description_length': np.mean([c['description_metrics']['length'] for c in top_performers]),
        }

        # Identify common patterns
        patterns = []

        # Pattern 1: Title structure
        titles_with_benefit_words = 0
        for comp in top_performers:
            title_lower = comp['title_metrics']['text'].lower()
            benefit_words = ['rapid', 'fast', 'effective', 'premium', 'advanced', 'ultimate',
                           'enhanced', 'hydration', 'multiplier', 'boost']
            if any(word in title_lower for word in benefit_words):
                titles_with_benefit_words += 1

        if titles_with_benefit_words / len(top_performers) >= 0.7:
            patterns.append({
                'pattern': 'functional_benefit_in_title',
                'description': f'{round((titles_with_benefit_words/len(top_performers))*100)}% include functional benefit in title',
                'examples': ['Rapid Rehydration', 'Hydration Multiplier', 'Ultimate Hydration'],
            })

        # Pattern 2: Sugar-free mentions
        sugar_free_mentions = 0
        for comp in top_performers:
            all_text = f"{comp['title_metrics']['text']} {' '.join([b['text'] for b in comp['bullet_metrics']['bullet_details']])}"
            if 'sugar' in all_text.lower() and ('free' in all_text.lower() or 'zero' in all_text.lower()):
                sugar_free_mentions += 1

        if sugar_free_mentions / len(top_performers) >= 0.6:
            patterns.append({
                'pattern': 'sugar_free_emphasis',
                'description': f'{round((sugar_free_mentions/len(top_performers))*100)}% mention "Sugar Free" or "Zero Sugar"',
                'examples': ['Sugar Free', 'Zero Sugar', 'No Added Sugar'],
            })

        # Pattern 3: Serving count in title
        serving_in_title = 0
        for comp in top_performers:
            title = comp['title_metrics']['text']
            if re.search(r'\d+[-\s]*(pack|count|servings?|sticks?)', title, re.IGNORECASE):
                serving_in_title += 1

        if serving_in_title / len(top_performers) >= 0.8:
            patterns.append({
                'pattern': 'serving_count_in_title',
                'description': f'{round((serving_in_title/len(top_performers))*100)}% specify serving count in title',
                'examples': ['6-Pack', '30 Servings', '20 Sticks'],
            })

        # Pattern 4: Bullet structure
        benefit_first_bullets = 0
        for comp in top_performers:
            if comp['bullet_metrics'].get('has_benefit_opening', False):
                benefit_first_bullets += 1

        if benefit_first_bullets / len(top_performers) >= 0.6:
            patterns.append({
                'pattern': 'benefit_first_bullet_structure',
                'description': f'{round((benefit_first_bullets/len(top_performers))*100)}% lead first bullet with benefit',
                'examples': ['KETO ELECTROLYTE SUPPLEMENT –', 'Rapid Rehydration Formula:', 'Premium Hydration Blend:'],
            })

        return {
            'count': len(top_performers),
            'threshold': self.top_performer_threshold,
            'patterns': patterns,
            'avg_metrics': {k: round(v, 1) for k, v in avg_metrics.items()},
        }

    def _compare_keywords(self) -> Dict:
        """Compare keyword usage against competitors"""
        # Get target keywords
        target_kw = self.target_analysis['keyword_analysis']['category_keywords']

        # Aggregate competitor keyword usage
        competitor_kw_usage = {}
        for kw in target_kw.keys():
            usage_counts = []
            for comp in self.competitor_analyses:
                count = comp['keyword_analysis']['category_keywords'].get(kw, 0)
                usage_counts.append(count)

            competitor_kw_usage[kw] = {
                'target_count': target_kw[kw],
                'competitor_avg': round(np.mean(usage_counts), 1) if usage_counts else 0,
                'competitor_max': max(usage_counts) if usage_counts else 0,
                'usage_rate': round(sum(1 for c in usage_counts if c > 0) / len(usage_counts) * 100, 1) if usage_counts else 0,
            }

        # Find most common keywords among competitors
        all_comp_keywords = []
        for comp in self.competitor_analyses:
            for kw_data in comp['keyword_analysis']['top_keywords'][:10]:
                all_comp_keywords.append(kw_data['word'])

        common_keywords = Counter(all_comp_keywords).most_common(10)

        return {
            'category_keyword_comparison': competitor_kw_usage,
            'most_common_competitor_keywords': [
                {'word': word, 'frequency': count}
                for word, count in common_keywords
            ],
        }

    def _identify_content_gaps(self) -> List[Dict]:
        """Identify gaps where target underperforms vs. competitors"""
        gaps = []
        benchmarks = self._calculate_category_benchmarks()
        target = self._get_target_summary()

        # Title length gap
        if target['title_length'] < benchmarks['title_length'] * 0.8:
            gaps.append({
                'area': 'title_length',
                'gap_type': 'underperforming',
                'target_value': target['title_length'],
                'benchmark_value': benchmarks['title_length'],
                'severity': 'medium',
                'description': f"Title is {round(benchmarks['title_length'] - target['title_length'])} chars shorter than average",
            })

        # Bullet count gap
        if target['bullet_count'] < benchmarks['bullet_count'] * 0.7:
            gaps.append({
                'area': 'bullet_count',
                'gap_type': 'underperforming',
                'target_value': target['bullet_count'],
                'benchmark_value': benchmarks['bullet_count'],
                'severity': 'high',
                'description': f"Has {round(benchmarks['bullet_count'] - target['bullet_count'])} fewer bullets than average",
            })

        # Description length gap
        if target['description_length'] < benchmarks['description_length'] * 0.8:
            gaps.append({
                'area': 'description_length',
                'gap_type': 'underperforming',
                'target_value': target['description_length'],
                'benchmark_value': benchmarks['description_length'],
                'severity': 'low',
                'description': f"Description is {round(benchmarks['description_length'] - target['description_length'])} chars shorter than average",
            })

        return gaps

    def _calculate_relative_performance(self) -> Dict:
        """Calculate how target performs relative to category"""
        target = self._get_target_summary()
        benchmarks = self._calculate_category_benchmarks()

        # Calculate percentile rankings
        all_title_lengths = [c['title_metrics']['length'] for c in self.competitor_analyses]
        all_bullet_counts = [c['bullet_metrics']['count'] for c in self.competitor_analyses]
        all_completeness = [c['content_completeness']['score'] for c in self.competitor_analyses]

        def calculate_percentile(value, values_list):
            if not values_list:
                return 50.0
            return round((sum(1 for v in values_list if v <= value) / len(values_list)) * 100, 1)

        return {
            'title_length_percentile': calculate_percentile(target['title_length'], all_title_lengths),
            'bullet_count_percentile': calculate_percentile(target['bullet_count'], all_bullet_counts),
            'completeness_percentile': calculate_percentile(target['completeness_score'], all_completeness),
            'vs_category_avg': {
                'title': 'below' if target['title_length'] < benchmarks['title_length'] else 'above',
                'bullets': 'below' if target['bullet_count'] < benchmarks['bullet_count'] else 'above',
                'description': 'below' if target['description_length'] < benchmarks['description_length'] else 'above',
            }
        }


import re  # Add missing import


def test_comparator():
    """Test the comparator with sample data"""
    # This would need actual SKU data loaded
    print("Comparator module loaded successfully")
    print("Run with actual data using data_loader")


if __name__ == "__main__":
    test_comparator()
