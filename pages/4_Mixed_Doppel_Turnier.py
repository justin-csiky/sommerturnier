import streamlit as st
import pandas as pd
from database import get_connection
st.markdown("""
<style>
    [data-testid="stMainMenu"] {display: none;}
    [data-testid="stToolbarActions"] {display: none;}
    [data-testid="appCreatorAvatar"] {display: none;}
    [data-testid="manage-app-button"] {display: none;}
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
conn = get_connection()
c = conn.cursor()
st.markdown("""
    <style>
        .block-container {
            padding-top: 0rem;
        }
    </style>
""", unsafe_allow_html=True)
st.set_page_config(page_title="Weihnachtsturnier",initial_sidebar_state="collapsed",layout="wide",page_icon=":badminton:")
def parse_to_int(v):
    try:
        return int(v)
    except:
        return 0
import random

def create_round(conn, team_ids, match_class, round_number):

    team_ids = list(team_ids)
    random.shuffle(team_ids)

    # Bisherige Begegnungen laden
    placeholders = ",".join("?" for _ in team_ids)

    rows = conn.execute(f"""
        SELECT team_id, opponent_id
        FROM opponents
        WHERE team_id IN ({placeholders})
    """, team_ids).fetchall()

    opponents = {(row[0], row[1]) for row in rows}

    # Freilos-Kandidaten nach bisherigen Freilosen sortieren
    bye_counts = dict(conn.execute(f"""
        SELECT id, swiss_byes FROM teams
        WHERE id IN ({placeholders})
    """, team_ids).fetchall())

    bye_candidates = sorted(
        team_ids,
        key=lambda team: bye_counts.get(team, 0)
    ) if len(team_ids) % 2 else [None]

    # Rekursive Suche nach einer vollständigen Paarung
    def pair(remaining):
        if not remaining:
            return []

        first = remaining[0]
        candidates = remaining[1:]
        random.shuffle(candidates)

        for other in candidates:
            if (first, other) in opponents:
                continue

            rest = [t for t in remaining if t not in (first, other)]
            result = pair(rest)

            if result is not None:
                return [(first, other)] + result

        return None

    pairings = None
    bye = None

    for candidate in bye_candidates:
        remaining = [t for t in team_ids if t != candidate]
        result = pair(remaining)

        if result is not None:
            pairings = result
            bye = candidate
            break

    if pairings is None:
        st.error("Keine vollständige Paarung ohne Wiederholungen möglich.")
    return pairings, bye
def print_table(r,group):
    h1, h2, h3, h4 = st.columns([.4,.1,.1,.1],gap="xsmall")
    h1.markdown(":blue[:material/group: **Team**]")
    h2.markdown("<div style='text-align:center'><p style='color: #21c354;'><b>W</b></p></div>", unsafe_allow_html=True)
    h3.markdown("<div style='text-align:center'><p style='color: #ff4b4b;'><b>L</b></p></div>", unsafe_allow_html=True)
    h4.markdown("<div style='text-align:center'><p style='color: #1c83e0;'><b>Set +/-</b></p></div>", unsafe_allow_html=True)
    table1=[]
    for i in r:
        if i[5]==group:
            table1.append([i[0],i[1],i[2],f"{i[3]} : {i[4]}"])
    if table1==[]:
        with st.container(horizontal=True):
            st.space("stretch")
            st.markdown(":white[Turnierleitung erstellt Gruppe...]")
            st.space("stretch")
    else:
        for name, wins, losses, diff in table1:
            c1, c2, c3, c4 = st.columns([.4,.1,.1,.1],gap="xsmall")
            c1.markdown(
                f"<div><p style='margin:0; line-height:1.5'>{name}</p></div>",
                unsafe_allow_html=True
            )
            c2.markdown(
                f"<div style='text-align:center'><p style='margin:0; line-height:1.5'>{wins}</p></div>",
                unsafe_allow_html=True
            )
            c3.markdown(
                f"<div style='text-align:center'><p style='margin:0; line-height:1.5'>{losses}</p></div>",
                unsafe_allow_html=True
            )
            c4.markdown(
                f"<div style='text-align:center'><p style='margin:0; line-height:1.5'>{diff}</p></div>",
                unsafe_allow_html=True
            )
        c1, c2, c3, c4 = st.columns([.4,.1,.1,.1],gap="xsmall")
        c1.space("stretch")
    return 0
def print_table_alt(r,group):
    table1=[]
    if c.execute("SELECT id FROM groups WHERE class='MX' and is_done=1 and group_name=?",(group,)).fetchone():
        col1="#CFB23F"
    else:
        col1="#FFFFFF"
    for i in r:
        points = i[5]-i[6]
        table1.append([i[0],i[1],i[2],f"{i[3]} : {i[4]}", f"{points}"])
    if table1==[]:
        with st.container(horizontal=True):
            st.space("stretch")
            st.markdown(":blue[Turnierleitung erstellt Gruppe...]")
            st.space("stretch")
    else:
        rows_html = ""
        for name, wins, losses, diff, pts in table1:
            rows_html += f'''<div class="row">
                    <div class="team"><span style="color:{col1}"><font size="2">{name}</font></span></div>
                    <div class="stat"><font size="2">{wins}</font></div>
                    <div class="stat"><font size="2">{losses}</font></div>
                    <div class="stat"><font size="2">{diff}</font></div>
                    <div class="stat"><font size="2">{pts}</font></div></div>'''
            col1="#FFFFFF"
        st.markdown(f"""
            <style>
            .scroll-table {{
                overflow-x: auto;
                width: 100%;
            }}
            .table-inner {{
                min-width: 400px;
            }}
            .row {{
                display: flex;
                align-items: center;

                padding: 10px 0;

                border-bottom: 1px solid #31333F;
            }}
            .header {{
                font-weight: bold;
                font-size: 20px;
            }}
            .team {{
                width: 300px;
                text-align: left;
            }}
            .stat {{
                width: 80px;
                text-align: center;
            }}
            </style>
            <div class="scroll-table">
                <div class="table-inner">
                    <div class="row header">
                        <div class="team" style="color:#1c83e1;"><font size="3">Team Name</font></div>
                        <div class="stat"style="color:#21c354;"><font size="3">W</font></div>
                        <div class="stat"style="color:#ff4b4b;"><font size="3">L</font></div>
                        <div class="stat" style="color:#1c83e1;"><font size="3">Sets</font></div>
                        <div class="stat" style="color:#1c83e1;"><font size="3">Pts +/-</font></div>
                    </div>
                    {rows_html}
                </div>
            </div>
            """, unsafe_allow_html=True)
def finish_group(gname):
    groupid = c.execute("SELECT id, class FROM groups WHERE class=? and group_name=?", ('MX',gname)).fetchone()
    c.execute("UPDATE groups SET is_done=1 WHERE id=?",(groupid[0],))
    conn.commit()
    teams = c.execute("SELECT id FROM teams WHERE class=? and team_group=? ORDER BY total_wins DESC, total_loses ASC, total_wsets DESC, total_lsets ASC, total_wpoints DESC, total_lpoints ASC", ('MX',gname)).fetchall()
    placement = 1
    for i in teams:
        id = i[0]
        c.execute("UPDATE teams SET group_placement=? WHERE id=?",(placement,id))
        placement+=1
    conn.commit()
    st.rerun()
view=st.query_params.get("view")
if "admin" not in st.session_state:
    st.session_state.admin = False
if "selected_match" not in st.session_state:
    st.session_state.selected_match = None
if "language" not in st.session_state:
    st.session_state.language = "german"
if "input_mode" not in st.session_state:
    st.session_state.input_mode = False
#------------------
#Top Bar
#------------------
if view != "display" and view!="display2":
    with st.container(horizontal=True):
        if st.button("🇩🇪"):
            st.session_state.language="german"
            st.rerun()
        if st.button("🇬🇧"):
            st.session_state.language="english"
            st.rerun()
        st.space("stretch")
        if st.button(":material/refresh: Reload",width=100):
            st.rerun()
    if st.session_state.language=="german":
        st.subheader("Mixed Doppel", anchor=False)
    elif st.session_state.language=="english":
        st.subheader("Mixed double", anchor=False)
else:
    st.session_state.language="english"
    st.subheader("Mixed double", anchor=False)
settings= c.execute("SELECT id, group_number, swiss_match_number FROM settings WHERE class =?",('MX',)).fetchall()
if st.session_state.admin and not st.session_state.input_mode and (view!="display" and view!="display2"):
    if st.session_state.language=="german":
        tab1,tab2=st.tabs(["Übersicht","Einstellungen"])
    elif st.session_state.language=="english":
        tab1,tab2=st.tabs(["Overview","Settings"])
    with tab1:
        with st.container(horizontal=True):
            st.space("stretch")
            with st.container(width=500):
                st.space("small")
                if st.session_state.language=="german":
                    grA = st.expander("Tabelle", on_change="rerun",key="ad_gruppeA",expanded=True)
                elif st.session_state.language=="english":
                    grA = st.expander("Tabel", on_change="rerun",key="ad_gruppeA",expanded=True)
                with grA:
                    raw = c.execute("""
                    SELECT name, total_wins DESC, total_loses ASC, total_wsets DESC, total_lsets ASC, total_wpoints DESC, total_lpoints ASC
                    FROM teams WHERE class=?
                    ORDER BY total_wins DESC, total_loses ASC, total_wsets DESC, total_lsets ASC, total_wpoints DESC, total_lpoints ASC
                    """,('MX',)).fetchall()
                    print_table_alt(raw,'A')
                    st.space("xsmall")
                    with st.container(horizontal=True):
                        st.space("stretch")
                        if c.execute("SELECT id, class FROM groups WHERE is_done=0 and class='MX' and group_name='A'").fetchone():
                            if st.button(":red[Gruppe beenden]",width=200,key="ad_bt_gruppeA"):
                                finish_group('A')
                        else:
                            if st.button(":red[Platzierung neu eintragen]",width=200,key="ad_bt2_gruppeA"):
                                finish_group('A')
                        st.space("stretch")
            st.space("stretch")
    with tab2:
        klasse = "MX"
        st.subheader(":material/Add_2: Add Team", anchor=False)
        with st.form("add_team", clear_on_submit=True,border=False):
            with st.container(horizontal=True):
                name = st.text_input("Team Name",width=200,label_visibility="collapsed",placeholder="Team Name")
                st.space("stretch")
                submit = st.form_submit_button(":material/Add_Circle:\u00A0\u00A0Add",width=100)
            if submit:
                if not name:
                    st.error("Enter name")
                else:
                    exists = c.execute("SELECT id FROM teams WHERE name=?", (name,)).fetchone()
                    if exists:
                        st.error("Team exists")
                    else:
                        c.execute("""
                            INSERT INTO teams (name, wins, loses, wsets, lsets, class, team_group, quaters_nr_winner, semis_nr_winner, finals_winner)
                            VALUES (?,0,0,0,0,?,?,0,0,0)
                        """, (name,klasse,"A"))
                        conn.commit()
                        groupcheck = c.execute("SELECT group_name FROM groups WHERE class=?", (klasse,)).fetchall()
                        checkbit=False
                        for names in groupcheck:
                            if names[0]=="A":
                                checkbit=True
                        if not checkbit:
                            c.execute("""
                                INSERT INTO groups (class, group_name, is_done)
                                VALUES (?,?,?)
                            """, (klasse,"A",0))
                            conn.commit()
                        st.rerun()
        st.divider()
        teams = c.execute("SELECT id, name FROM teams WHERE class=?",(klasse,)).fetchall()
        team_dict = {name: tid for tid, name in teams}
        names = list(team_dict.keys())
        st.subheader(":material/Add_2: Add Match", anchor=False)
        with st.form("add_match", clear_on_submit=True, border=False):
            with st.container(horizontal=True,border=False, vertical_alignment="center",key="first"):
                p1_name = st.selectbox("Team 1", names,width=200,placeholder="Team 1",label_visibility="collapsed", index=None)
                p2_name = st.selectbox("Team 2", names,width=200,placeholder="Team 2",label_visibility="collapsed", index=None)
                st.space("stretch")
                submit = st.form_submit_button(":material/Add_Circle:\u00A0\u00A0Add",width=100)
            if submit:                               
                c.execute("""
                    INSERT INTO matches (player1_id, player2_id, court, is_visible, match_class, stage)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (team_dict[p1_name], team_dict[p2_name], 0,0 ,klasse, "Group"))
                conn.commit()
                st.rerun()
        st.divider()
        if len(c.execute("SELECT 1 FROM teams WHERE class=?",(klasse,)).fetchall())>2 and c.execute("SELECT 1 FROM matches WHERE match_class=? and is_done=0",(klasse,)).fetchone() is None:
            round_num=c.execute("SELECT swiss_match_number FROM settings WHERE class=?",(klasse,)).fetchone()[0]
            team_ids=[row[0] for row in c.execute("SELECT id FROM teams WHERE class=?",(klasse,)).fetchall()]
            if st.button("Matches erzeugen",key="match_gen_2",width=200):
                pairings, bye = create_round(c,team_ids,"MX",round_num+1)
                if pairings is not None:
                    # Neue Runde erstellen
                    cursor = c.execute("""
                        INSERT INTO rounds (round_number, bye_team_id, class)
                        VALUES (?, ?, ?)
                    """, (round_num+1, bye, klasse))

                    round_id = cursor.lastrowid

                    # Matches und Gegner speichern
                    for team1, team2 in pairings:

                        c.execute("""
                            INSERT INTO matches (player1_id, player2_id,court,is_visible, match_class, round_id)
                            VALUES (?, ?,0,0, ?, ?)
                        """, (team1, team2, klasse, round_id))

                        c.execute("""
                            INSERT INTO opponents (team_id, opponent_id, round_id)
                            VALUES (?, ?, ?), (?, ?, ?)
                        """, (team1, team2, round_id, team2, team1, round_id))

                    if bye is not None:
                        c.execute("""
                            UPDATE teams SET swiss_byes = swiss_byes + 1
                            WHERE id = ?
                        """, (bye,))
                    c.execute("UPDATE settings SET swiss_match_number=? WHERE class=?",(round_num+1,klasse))
                    conn.commit()
                    st.rerun()


        
elif view!="display" and view!="display2":
    if st.session_state.language=="german":
        tab1= st.tabs(["Übersicht"])
    elif st.session_state.language=="english":
        tab1= st.tabs(["Overview"])
    with tab1[0]:
        with st.container(horizontal=True):
            st.space("stretch")
            with st.container(width=600):
                st.space("small")
                if st.session_state.language=="german":
                    grA = st.expander("Tabelle", on_change="rerun",key="ad_gruppeA",expanded=True)
                elif st.session_state.language=="english":
                    grA = st.expander("Tabel", on_change="rerun",key="ad_gruppeA",expanded=True)
                with grA:
                    raw = c.execute("""
                    SELECT name, total_wins DESC, total_loses ASC, total_wsets DESC, total_lsets ASC, total_wpoints DESC, total_lpoints ASC
                    FROM teams WHERE class LIKE '%MX%'
                    ORDER BY total_wins DESC, total_loses ASC, total_wsets DESC, total_lsets ASC, total_wpoints DESC, total_lpoints ASC
                    """).fetchall()
                    print_table_alt(raw,'A')
            st.space("stretch")
elif view=="display":
    with st.container(horizontal=True):
                st.space("stretch")
                with st.container(width=600):
                    st.space("small")
                    with st.expander("Tabel", on_change="rerun",key="ad_gruppeA",expanded=True):
                        raw = c.execute("""
                        SELECT name, total_wins DESC, total_loses ASC, total_wsets DESC, total_lsets ASC, total_wpoints DESC, total_lpoints ASC
                        FROM teams WHERE class LIKE '%MX%'
                        ORDER BY total_wins DESC, total_loses ASC, total_wsets DESC, total_lsets ASC, total_wpoints DESC, total_lpoints ASC
                        """).fetchall()
                        print_table_alt(raw,'A')
                st.space("stretch")