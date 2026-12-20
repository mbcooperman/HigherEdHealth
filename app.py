"""HigherEd Health dashboard (SPEC.md Build plan, step 5).

    streamlit run app.py

Reads dashboard.db, which build_database.py creates.
"""
import streamlit as st

from dashboard import common

st.set_page_config(page_title="HigherEd Health", page_icon=":material/school:", layout="wide")
common.require_database()
st.navigation([
    st.Page("dashboard/school.py", title="School", icon=":material/school:", default=True),
    st.Page("dashboard/rankings.py", title="Rankings", icon=":material/format_list_numbered:"),
    st.Page("dashboard/methodology.py", title="Methodology", icon=":material/menu_book:"),
]).run()
