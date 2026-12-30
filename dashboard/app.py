from pathlib import Path
import sys,sqlite3
import pandas as pd
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.db import init_db,connect
init_db()
st.set_page_config(page_title="UPSC Intelligence",page_icon="🎓",layout="wide")
st.title("UPSC Syllabus & PYQ Intelligence")
st.caption("Source-first research workspace · 2017–2026 · PSIR optional")
def read(sql,params=()):
    with connect() as c:
        return pd.read_sql_query(sql,c,params=params)
with connect() as c:
    qn=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    sn=c.execute("SELECT COUNT(*) FROM syllabus_nodes").fetchone()[0]
    src=c.execute("SELECT COUNT(*) FROM sources").fetchone()[0]
    vm=c.execute("SELECT COUNT(*) FROM question_topic_map WHERE review_status='verified'").fetchone()[0]
a,b,d,e=st.columns(4)
a.metric("PYQs",qn); b.metric("Syllabus nodes",sn); d.metric("Sources",src); e.metric("Verified mappings",vm)
page=st.sidebar.radio("Workspace",["Overview","Sources","Syllabus","PYQs","Mapping","Trends","Learning","Performance"])
if page=="Overview":
    st.info("No historical PYQs are bundled. Register official source PDFs, extract and review their text, import questions, and map them before drawing trend conclusions.")
    st.write("Coverage targets: Prelims GS-I & CSAT; Mains GS-I–IV; Essay; Interview; PSIR Paper I & II.")
    st.dataframe(read("SELECT exam_year,stage,COUNT(*) AS questions FROM questions GROUP BY exam_year,stage ORDER BY exam_year,stage"),use_container_width=True)
elif page=="Sources":
    with st.form("source"):
        sid=st.text_input("Source ID"); title=st.text_input("Title"); url=st.text_input("Official URL")
        typ=st.selectbox("Type",["notification","syllabus","question_paper","answer_key","report","other"])
        year=st.number_input("Year",2017,2035,2026)
        if st.form_submit_button("Register"):
            try:
                with connect() as c:
                    c.execute("INSERT INTO sources(source_id,title,url,document_type,exam_year) VALUES(?,?,?,?,?)",(sid,title,url,typ,int(year)))
                st.success("Registered")
            except Exception as ex: st.error(str(ex))
    st.dataframe(read("SELECT * FROM sources ORDER BY exam_year DESC"),use_container_width=True)
elif page=="Syllabus":
    with st.form("syllabus"):
        nid=st.text_input("Node ID"); parent=st.text_input("Parent ID")
        stage=st.selectbox("Stage",["Prelims","Mains","Essay","Optional","Interview","Qualifying"])
        paper=st.text_input("Paper code"); subject=st.text_input("Subject")
        level=st.selectbox("Level",[1,2,3,4]); title=st.text_input("Topic / micro-topic")
        official=st.text_area("Exact official wording")
        if st.form_submit_button("Add node"):
            try:
                with connect() as c:
                    c.execute("INSERT INTO syllabus_nodes(node_id,parent_id,exam_stage,paper_code,subject,level,title,official_text) VALUES(?,?,?,?,?,?,?,?)",(nid,parent or None,stage,paper,subject,level,title,official or None))
                st.success("Added")
            except Exception as ex: st.error(str(ex))
    st.dataframe(read("SELECT * FROM syllabus_nodes ORDER BY exam_stage,paper_code,level,title"),use_container_width=True)
elif page=="PYQs":
    st.dataframe(read("SELECT * FROM questions ORDER BY exam_year DESC,stage,paper_code,question_number"),use_container_width=True)
elif page=="Mapping":
    st.write("Mappings are stored separately; only verified mappings count in trend analysis.")
    st.dataframe(read("SELECT m.*,q.exam_year,q.paper_code,s.title FROM question_topic_map m JOIN questions q USING(question_id) JOIN syllabus_nodes s USING(node_id)"),use_container_width=True)
elif page=="Trends":
    df=read("SELECT s.title,s.subject,q.stage,COUNT(*) AS question_count FROM question_topic_map m JOIN questions q USING(question_id) JOIN syllabus_nodes s USING(node_id) WHERE m.review_status='verified' GROUP BY s.node_id,q.stage ORDER BY question_count DESC")
    st.caption("Only verified mappings are counted. Frequency is descriptive, not a prediction.")
    if df.empty: st.warning("No verified question-to-topic mappings yet.")
    else:
        st.dataframe(df,use_container_width=True)
        st.bar_chart(df.set_index("title")["question_count"])
elif page=="Learning":
    st.dataframe(read("SELECT * FROM learning_items"),use_container_width=True)
elif page=="Performance":
    st.dataframe(read("SELECT * FROM learner_attempts ORDER BY attempted_at DESC"),use_container_width=True)
