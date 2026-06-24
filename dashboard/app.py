"""
📊 Streamlit Dashboard — Visual analytics for job applications.
Launch with: streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
from datetime import datetime

from core.database import get_jobs, get_applications, get_stats, create_tables


def main():
    """Main dashboard application."""
    st.set_page_config(
        page_title="AI Job Applier Dashboard",
        page_icon="🤖",
        layout="wide",
    )

    # Initialize database
    create_tables()

    # Header
    st.title("🤖 AI Job Applier Dashboard")
    st.markdown("---")

    # Get statistics
    stats = get_stats()

    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📋 Total Jobs Found", stats.get("total_jobs", 0))
    with col2:
        st.metric("🎯 Matched", stats.get("matched", 0))
    with col3:
        st.metric("📬 Applied", stats.get("applied", 0))
    with col4:
        st.metric("📊 Avg Match Score", f"{stats.get('avg_match_score', 0)}%")

    st.markdown("---")

    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    portal_filter = st.sidebar.selectbox(
        "Portal", ["All", "LinkedIn", "Naukri", "Indeed"]
    )
    status_filter = st.sidebar.selectbox(
        "Status", ["All", "Matched", "Applied", "Interview", "Rejected"]
    )
    min_score = st.sidebar.slider("Min Match Score", 0, 100, 70)

    # Fetch filtered data
    portal = portal_filter.lower() if portal_filter != "All" else None
    status = status_filter.lower() if status_filter != "All" else None
    jobs = get_jobs(status=status, portal=portal, min_score=min_score)

    if jobs:
        df = pd.DataFrame(jobs)

        # Charts row
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🌐 Jobs by Portal")
            if "portal" in df.columns:
                portal_counts = df["portal"].value_counts()
                st.bar_chart(portal_counts)

        with col2:
            st.subheader("🎯 Match Score Distribution")
            if "match_score" in df.columns:
                st.bar_chart(df["match_score"].value_counts(bins=10).sort_index())

        st.markdown("---")

        # Jobs Table
        st.subheader(f"📋 Jobs ({len(jobs)} total)")
        display_cols = ["title", "company", "location", "portal", "match_score", "status"]
        available_cols = [c for c in display_cols if c in df.columns]
        st.dataframe(
            df[available_cols],
            use_container_width=True,
            hide_index=True,
        )

        # Export button
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Export to CSV",
            data=csv,
            file_name=f"jobs_export_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )
    else:
        st.info(
            "🔍 No jobs found yet. Run `python main.py search` to start searching!"
        )

    # Footer
    st.markdown("---")
    st.markdown(
        "<center>Built with ❤️ by AI Job Applier Bot</center>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()