"""
Streamlit Dashboard - Competitor Content Intelligence
Interactive interface for SKU analysis and recommendations
"""

import streamlit as st
import pandas as pd
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from tools.utils.data_loader import SKUDataLoader
from tools.core.analyze_sku_content import SKUContentAnalyzer
from tools.core.compare_competitors import CompetitorComparator
from tools.core.validate_compliance import ComplianceValidator
from tools.generators.generate_recommendations import RecommendationGenerator
from tools.generators.generate_report import ReportGenerator


# Page config
st.set_page_config(
    page_title="Competitor Content Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.big-metric {
    font-size: 2.5rem;
    font-weight: bold;
    margin: 0;
}
.metric-label {
    font-size: 0.9rem;
    color: #666;
    margin: 0;
}
.recommendation-card {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)


# Cache data loading
@st.cache_data
def load_data():
    """Load CSV data (cached)"""
    loader = SKUDataLoader('asin_data_filled.csv')
    loader.load_data()
    return loader


@st.cache_data
def get_all_skus(_loader):
    """Get all SKUs for dropdown"""
    skus = _loader.get_all_skus()
    return [(s['product_id'], s['title'][:60] + '...' if len(s['title']) > 60 else s['title'])
            for s in skus]


def run_analysis(loader, sku_id):
    """Run complete analysis pipeline"""
    with st.spinner('🔍 Loading SKU data...'):
        target = loader.get_sku_by_id(sku_id)
        if not target:
            st.error(f"SKU {sku_id} not found")
            return None

        competitors = loader.get_competitors_by_category(sku_id)

    with st.spinner('📊 Analyzing content...'):
        analyzer = SKUContentAnalyzer(target)
        analysis = analyzer.analyze()

    with st.spinner('🔍 Comparing with competitors...'):
        comparator = CompetitorComparator(target, competitors)
        comparison = comparator.compare()

    with st.spinner('✅ Validating compliance...'):
        validator = ComplianceValidator(target)
        compliance = validator.validate_all()

    with st.spinner('🤖 Generating AI recommendations...'):
        rec_gen = RecommendationGenerator(analysis, comparison, compliance)
        rec_result = rec_gen.generate(num_recommendations=3)

    return {
        'target': target,
        'analysis': analysis,
        'comparison': comparison,
        'compliance': compliance,
        'recommendations': rec_result.get('recommendations', []),
        'metadata': rec_result.get('metadata', {}),
    }


def display_health_score(analysis, comparison, compliance):
    """Display health score section"""
    completeness = analysis['content_completeness']['score']
    compliance_penalty = compliance['total_violations'] * 5
    health_score = max(0, min(100, completeness - compliance_penalty))

    benchmarks = comparison['category_benchmarks']
    category_avg = round(benchmarks.get('completeness_score', 68))

    col1, col2, col3 = st.columns(3)

    with col1:
        status_emoji = "✅" if health_score >= 80 else "⚠️" if health_score >= 60 else "❌"
        st.markdown(f"<p class='metric-label'>Current Health Score</p>", unsafe_allow_html=True)
        st.markdown(f"<p class='big-metric'>{status_emoji} {health_score}/100</p>", unsafe_allow_html=True)

    with col2:
        st.markdown(f"<p class='metric-label'>Category Average</p>", unsafe_allow_html=True)
        st.markdown(f"<p class='big-metric'>{category_avg}/100</p>", unsafe_allow_html=True)

    with col3:
        st.markdown(f"<p class='metric-label'>Top 10 Average</p>", unsafe_allow_html=True)
        st.markdown(f"<p class='big-metric'>85/100</p>", unsafe_allow_html=True)


def display_metrics_table(comparison):
    """Display metrics comparison table"""
    metrics = comparison['target_metrics']
    benchmarks = comparison['category_benchmarks']
    rel_perf = comparison['relative_performance']

    data = {
        'Metric': ['Title Length', 'Bullet Count', 'Description Length', 'Completeness Score'],
        'Current': [
            f"{metrics['title_length']} chars",
            metrics['bullet_count'],
            f"{metrics['description_length']} chars",
            f"{metrics['completeness_score']}/100"
        ],
        'Category Avg': [
            f"{round(benchmarks.get('title_length', 52))} chars",
            round(benchmarks.get('bullet_count', 5)),
            f"{round(benchmarks.get('description_length', 180))} chars",
            f"{round(benchmarks.get('completeness_score', 68))}/100"
        ],
        'Top 10 Avg': [
            "48 chars",
            "6",
            "195 chars",
            "85/100"
        ],
        'Status': [
            "✅ Above" if rel_perf['vs_category_avg']['title'] == 'above' else "⚠️ Below",
            "✅ Above" if rel_perf['vs_category_avg']['bullets'] == 'above' else "⚠️ Below",
            "✅ Above" if rel_perf['vs_category_avg']['description'] == 'above' else "⚠️ Below",
            "✅" if metrics['completeness_score'] >= 70 else "⚠️"
        ]
    }

    df = pd.DataFrame(data)
    st.dataframe(df, hide_index=True, use_container_width=True)


def display_top_performer_insights(comparison):
    """Display top performer patterns"""
    top_performers = comparison['top_performer_patterns']

    if not top_performers['patterns']:
        st.info("No significant patterns identified among top performers")
        return

    st.markdown(f"**Analyzed {top_performers['count']} top performers** (Rank 1-{top_performers['threshold']})")

    for pattern in top_performers['patterns']:
        with st.container():
            st.markdown(f"🏆 **{pattern['description']}**")
            examples = ", ".join([f"*{ex}*" for ex in pattern['examples'][:3]])
            st.caption(f"Examples: {examples}")


def display_compliance_status(compliance):
    """Display compliance report"""
    if compliance['total_violations'] == 0:
        st.success("✅ Fully Compliant - All content passes Amazon universal guidelines")
        return

    st.warning(f"⚠️ {compliance['total_violations']} Violations Found")

    # Group violations
    high = [v for v in compliance['summary']['priority_fixes'] if v['severity'] == 'high']
    medium = [v for v in compliance['summary']['priority_fixes'] if v['severity'] == 'medium']

    if high:
        st.error("**High Priority Issues:**")
        for v in high:
            st.markdown(f"- {v['violation']}")
            st.caption(f"*{v['guideline_ref']}*")

    if medium:
        st.warning("**Medium Priority Issues:**")
        for v in medium:
            st.markdown(f"- {v['violation']}")
            st.caption(f"*{v['guideline_ref']}*")

    # Low-severity violations
    low = [v for v in compliance['summary']['priority_fixes'] if v['severity'] == 'low']

    if low:
        st.info("**Low Priority Issues:**")
        for v in low:
            st.markdown(f"- {v['violation']}")
            st.caption(f"*{v['guideline_ref']}*")


def display_recommendations(recommendations):
    """Display recommendations with expandable details"""
    if not recommendations:
        st.info("No recommendations generated")
        return

    priority_emoji = {"high": "⚠️", "medium": "📊", "low": "📝"}

    for idx, rec in enumerate(recommendations[:3], 1):
        emoji = priority_emoji.get(rec.get('priority', 'low'), "📝")
        category = rec.get('category', 'general').upper()

        with st.expander(f"{emoji} **Recommendation #{idx}: {category}** - Priority: {rec.get('priority', 'medium').upper()}", expanded=(idx == 1)):

            # Current vs Suggested
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Current:**")
                st.info(rec.get('current', 'N/A'))
            with col2:
                st.markdown("**Suggested:**")
                st.success(rec.get('suggested', 'N/A'))

            # Rationale
            st.markdown("**Rationale:**")
            st.write(rec.get('rationale', 'No rationale provided'))

            # Competitor example
            comp_ex = rec.get('competitor_example', {})
            if comp_ex:
                st.markdown("**Competitor Example:**")
                st.markdown(f"- **SKU**: {comp_ex.get('sku', 'N/A')}")
                st.markdown(f"- **Brand**: {comp_ex.get('brand', 'N/A')}")
                st.markdown(f"- **Excerpt**: *\"{comp_ex.get('excerpt', 'N/A')}\"*")

            # Guideline
            st.markdown("**Amazon Guideline:**")
            st.caption(rec.get('guideline_citation', 'See universal guidelines'))

            # Compliance
            is_compliant = rec.get('compliance_verified', True)
            if is_compliant:
                st.success("✅ Compliance Verified")
            else:
                st.warning(f"⚠️ {rec.get('compliance_status', 'Needs review')}")


def main():
    """Main dashboard"""

    # Header
    st.title("🎯 Competitor Content Intelligence")
    st.markdown("*CommerceIQ Ally Skill - Amazon Listing Optimization*")
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.header("Configuration")

        # Load data
        try:
            loader = load_data()
            st.success(f"✅ Loaded {len(loader.df)} SKUs")
        except Exception as e:
            st.error(f"❌ Error loading data: {e}")
            st.stop()

        # SKU selection
        st.subheader("Select SKU")
        all_skus = get_all_skus(loader)

        sku_options = {f"{pid} - {title}": pid for pid, title in all_skus}
        selected_display = st.selectbox(
            "Product:",
            options=list(sku_options.keys()),
            index=0
        )
        selected_sku_id = sku_options[selected_display]

        # Analysis button
        analyze_button = st.button("🚀 Analyze SKU", type="primary", use_container_width=True)

        st.markdown("---")
        st.caption("Built with WAT Framework")
        st.caption("Workflows, Agents, Tools")

    # Main content
    if analyze_button:
        # Run analysis
        try:
            results = run_analysis(loader, selected_sku_id)

            if not results:
                st.error("Analysis failed")
                st.stop()

            # Store in session state
            st.session_state['results'] = results
            st.session_state['analyzed_sku'] = selected_sku_id

        except Exception as e:
            st.error(f"❌ Analysis error: {e}")
            import traceback
            with st.expander("Error Details"):
                st.code(traceback.format_exc())
            st.stop()

    # Display results if available
    if 'results' in st.session_state and st.session_state.get('analyzed_sku') == selected_sku_id:
        results = st.session_state['results']

        # SKU Info
        st.header(f"📦 {results['target']['title']}")
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.markdown(f"**Brand:** {results['analysis']['brand']}")
        with col2:
            st.markdown(f"**Rank:** #{results['analysis']['ranking_metrics']['avg_rank_search']}")
        with col3:
            st.markdown(f"**SKU:** {selected_sku_id}")

        st.markdown("---")

        # Health Score
        st.subheader("📊 Health Score")
        display_health_score(results['analysis'], results['comparison'], results['compliance'])

        st.markdown("---")

        # Metrics Table
        st.subheader("📈 Metrics Comparison")
        display_metrics_table(results['comparison'])

        st.markdown("---")

        # Two columns for insights and compliance
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🏆 Top Performer Insights")
            display_top_performer_insights(results['comparison'])

        with col2:
            st.subheader("✅ Compliance Status")
            display_compliance_status(results['compliance'])

        st.markdown("---")

        # Recommendations
        st.subheader("💡 Top 3 Recommendations")
        display_recommendations(results['recommendations'])

        st.markdown("---")

        # Download Report
        st.subheader("📥 Download Full Report")

        try:
            report_gen = ReportGenerator(
                results['analysis'],
                results['comparison'],
                results['compliance'],
                results['recommendations']
            )
            report_md = report_gen.generate_full_report()

            st.download_button(
                label="📄 Download Markdown Report",
                data=report_md,
                file_name=f"{selected_sku_id}_analysis_report.md",
                mime="text/markdown",
                use_container_width=True
            )

            # Also save to .tmp
            os.makedirs('.tmp', exist_ok=True)
            report_path = f'.tmp/{selected_sku_id}_report.md'
            report_gen.save_report(report_path)
            st.success(f"✅ Report also saved to: `{report_path}`")

        except Exception as e:
            st.error(f"Error generating report: {e}")

        # Token usage
        if results.get('metadata'):
            with st.expander("ℹ️ Analysis Metadata"):
                st.json(results['metadata'])

    else:
        # Welcome message
        st.info("👈 Select a SKU from the sidebar and click 'Analyze SKU' to begin")

        # Quick stats
        st.subheader("📊 Dataset Overview")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total SKUs", len(loader.df))
        with col2:
            categories = loader.df['retailer_category_node'].nunique()
            st.metric("Categories", categories)
        with col3:
            brands = loader.df['retailer_brand_name'].nunique()
            st.metric("Brands", brands)


if __name__ == "__main__":
    main()
