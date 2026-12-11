import streamlit as st
from datetime import datetime

from database import initialize_database

# --- UI CLEANUP ---
st.markdown("""
<style>
    a[href*="streamlit.io/cloud"] {
        hidden: true;
        display: none;
        visibility: hidden;
    }
    ._terminalButton_rix23_138 {display:none;}      
    [data-testid="stMainMenu"] {display: none;}
            
    [data-testid="stToolbarActions"] {display: none;}
            
    div:has([data-testid="appCreatorAvatar"]) {display: none !important;}
            
    [data-testid="manage-app-button"] {display: none;}
            
    a[href*="https://streamlit.io/cloud"] {display: none !important;}
            
    footer {display: none;}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
    /* Hide bottom-right floating button */
    button[kind="header"] {
        visibility: hidden;
    }

    /* Extra fallback selectors */
    [data-testid="stStatusWidget"] {
        display: none;
    }

    .stDeployButton {
        display: none;
    }
</style>
""", unsafe_allow_html=True)
st.markdown(
    """
    <style>
    .css-1jc7ptx, .e1ewe7hr3, .viewerBadge_container__1QSob,
    .styles_viewerBadge__1yB5_, .viewerBadge_link__1S137,
    .viewerBadge_text__1JaDK {
        display: none;
    }
    </style>
    """,
    unsafe_allow_html=True
)
st.set_page_config(page_title="Weihnachtsturnier",initial_sidebar_state="collapsed",layout="wide",page_icon=":badminton:")
pages={
    "Winterturnier":[
        st.Page("./pages/1_Home.py",title="Home"),
        st.Page("./pages/2_Matches.py",title="Matches"),
        st.Page("./pages/3_Level_1_und_2_Turnier.py",title="Level 1/2 Doppel"),
        st.Page("./pages/4_Mixed_Doppel_Turnier.py",title="Mixed Doppel"),
        st.Page("./pages/5_Damen_Doppel_Turnier.py",title="Damen Doppel"),
        st.Page("./pages/6_Herren_Doppel_Turnier.py",title="Herren Doppel"),
        st.Page("./pages/10_Admin_login.py",title="Admin"),
    ]
}
pg = st.navigation(
    pages,
    position="sidebar"
)
pg.run()