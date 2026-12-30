from pathlib import Path
import sys, sqlite3, hashlib, datetime
import pandas as pd
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.db import init_db,connect
init_db()
st.set_page_config(page_title="UPSC Intelligence",page_icon="🎓",layout="wide")
st.title("UPSC Syllabus & PYQ Intelligence")
st.caption("Source-first research workspace · target window 2017–2026 · PSIR optional")

def read(sql,params=()):
    with connect() as c:
        return pd.read_sql_query(sql,c,params=params)
def execute(sql,params=()):
    with connect() as c:
        c.execute(sql,params)

with connect() as c:
    metrics=[
        c.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
        c.execute("SELECT COUNT(*) FROM syllabus_nodes").fetchone()[0],
        c.execute("SELECT COUNT(*) FROM sources").fetchone()[0],
        c.execute("SELECT COUNT(*) FROM question_topic_map WHERE review_status='verified'").fetchone()[0]
    ]
cols=st.columns(4)
for col,label,value in zip(cols,["PYQs","Syllabus nodes","Sources","Verified mappings"],metrics):
    col.metric(label,value)

page=st.sidebar.radio("Workspace",["Overview","Sources","Syllabus","PYQ import","PYQ repository","Topic mapping","Trend analytics","Learning tracker","Performance"])
if page=="Overview":
    st.warning("This is a source-first software workspace, not a pre-populated PYQ bank. Register official documents and import reviewed questions before interpreting trends.")
    st.write("Coverage targets: Prelims GS-I and CSAT; Mains GS-I–IV; Essay; Interview; PSIR Paper I and II.")
    st.subheader("Question coverage")
    df=read("SELECT exam_year,stage,paper_code,COUNT(*) AS questions FROM questions GROUP BY exam_year,stage,paper_code ORDER BY exam_year,stage,paper_code")
    st.dataframe(df,use_container_width=True)
elif page=="Sources":
    with st.form("source_add"):
        sid=st.text_input("Unique source ID")
        title=st.text_input("Document title")
        authority=st.text_input("Issuing authority",value="UPSC")
        url=st.text_input("Exact official URL")
        typ=st.selectbox("Document type",["notification","syllabus","question_paper","answer_key","report","other"])
        year=st.number_input("Year (0 if not applicable)",min_value=0,max_value=2035,value=2026)
        if st.form_submit_button("Register source"):
            try:
                execute("INSERT INTO sources(source_id,title,authority,url,document_type,exam_year) VALUES(?,?,?,?,?,?)",(sid,title,authority,url,typ,int(year) or None))
                st.success("Source registered as discovered. Verify the actual document before marking it verified.")
            except Exception as ex: st.error(str(ex))
    df=read("SELECT source_id,title,authority,document_type,exam_year,status,verification_note,url FROM sources ORDER BY exam_year DESC")
    st.dataframe(df,use_container_width=True)
    if not df.empty:
        sid=st.selectbox("Source to update",df.source_id.tolist())
        status=st.selectbox("Verification status",["discovered","downloaded","extracted","verified","rejected","pending"])
        note=st.text_input("Verification note")
        if st.button("Update source status"):
            execute("UPDATE sources SET status=?,verification_note=? WHERE source_id=?",(status,note,sid))
            st.success("Source status updated.")
elif page=="Syllabus":
    with st.form("syllabus_add"):
        nid=st.text_input("Node ID")
        parent=st.text_input("Parent node ID (optional)")
        stage=st.selectbox("Stage",["Prelims","Mains","Essay","Optional","Interview","Qualifying"])
        paper=st.text_input("Paper code")
        subject=st.text_input("Subject")
        level=st.selectbox("Hierarchy level",[1,2,3,4])
        title=st.text_input("Topic / micro-topic")
        official=st.text_area("Exact official syllabus wording (if available)")
        if st.form_submit_button("Add syllabus node"):
            try:
                execute("INSERT INTO syllabus_nodes(node_id,parent_id,exam_stage,paper_code,subject,level,title,official_text) VALUES(?,?,?,?,?,?,?,?)",(nid,parent or None,stage,paper,subject,level,title,official or None))
                st.success("Syllabus node added.")
            except Exception as ex: st.error(str(ex))
    st.dataframe(read("SELECT * FROM syllabus_nodes ORDER BY exam_stage,paper_code,level,title"),use_container_width=True)
elif page=="PYQ import":
    st.caption("Required CSV columns: exam_year, stage, paper_code, question_number, question_text. Optional: question_language, source_id, page_number.")
    upload=st.file_uploader("Upload reviewed question CSV",type=["csv"])
    if upload is not None and st.button("Import questions"):
        try:
            df=pd.read_csv(upload).fillna("")
            required={"exam_year","stage","paper_code","question_number","question_text"}
            missing=required-set(df.columns)
            if missing: st.error("Missing columns: "+", ".join(sorted(missing)))
            else:
                added=0
                with connect() as c:
                    for _,r in df.iterrows():
                        key="|".join(str(r[k]).strip() for k in ["exam_year","stage","paper_code","question_number"])
                        qid="Q-"+hashlib.sha256(key.encode()).hexdigest()[:16]
                        cur=c.execute("INSERT OR IGNORE INTO questions(question_id,exam_year,stage,paper_code,question_number,question_text,question_language,source_id,page_number) VALUES(?,?,?,?,?,?,?,?,?)",(qid,int(r["exam_year"]),str(r["stage"]),str(r["paper_code"]),str(r["question_number"]),str(r["question_text"]),str(r.get("question_language") or "English"),str(r.get("source_id") or "") or None,int(r["page_number"]) if str(r.get("page_number") or "").strip() else None))
                        added+=cur.rowcount
                st.success(f"Imported {added} new questions. Duplicate identifiers were skipped.")
        except Exception as ex: st.error(f"Import failed: {ex}")
elif page=="PYQ repository":
    years=read("SELECT DISTINCT exam_year FROM questions ORDER BY exam_year DESC")
    if not years.empty:
        year=st.selectbox("Filter year",["All"]+years.exam_year.astype(str).tolist())
        sql="SELECT * FROM questions"
        params=()
        if year!="All": sql+=" WHERE exam_year=?"; params=(int(year),)
        sql+=" ORDER BY exam_year DESC,stage,paper_code,question_number"
        st.dataframe(read(sql,params),use_container_width=True)
    else: st.info("No questions imported yet.")
elif page=="Topic mapping":
    qs=read("SELECT question_id,exam_year,stage,paper_code,question_number,substr(question_text,1,150) AS preview FROM questions ORDER BY exam_year DESC")
    nodes=read("SELECT node_id,title,exam_stage,paper_code FROM syllabus_nodes ORDER BY exam_stage,paper_code,title")
    if qs.empty or nodes.empty:
        st.info("Import questions and create syllabus nodes before mapping.")
    else:
        qid=st.selectbox("Question",qs.question_id.tolist(),format_func=lambda x: f"{x} · "+qs.loc[qs.question_id==x,"preview"].iloc[0])
        nid=st.selectbox("Syllabus micro-topic",nodes.node_id.tolist(),format_func=lambda x: f"{x} · "+nodes.loc[nodes.node_id==x,"title"].iloc[0])
        kind=st.selectbox("Mapping type",["primary","secondary"])
        confidence=st.slider("Mapping confidence",0.0,1.0,0.8,0.05)
        verified=st.checkbox("I checked the original paper and confirm this mapping")
        note=st.text_input("Review note")
        if st.button("Save topic mapping"):
            execute("INSERT INTO question_topic_map(question_id,node_id,mapping_type,review_status,confidence,review_note) VALUES(?,?,?,?,?,?) ON CONFLICT(question_id,node_id) DO UPDATE SET mapping_type=excluded.mapping_type,review_status=excluded.review_status,confidence=excluded.confidence,review_note=excluded.review_note",(qid,nid,kind,"verified" if verified else "pending",confidence,note))
            st.success("Mapping saved.")
    st.dataframe(read("SELECT m.question_id,m.node_id,m.mapping_type,m.review_status,m.confidence,m.review_note FROM question_topic_map m ORDER BY m.review_status"),use_container_width=True)
elif page=="Trend analytics":
    st.caption("Only human-verified mappings are counted. Historical frequency is descriptive, not a forecast.")
    df=read("SELECT s.title,s.subject,q.stage,q.exam_year,COUNT(*) AS question_count FROM question_topic_map m JOIN questions q USING(question_id) JOIN syllabus_nodes s USING(node_id) WHERE m.review_status='verified' GROUP BY s.node_id,q.stage,q.exam_year ORDER BY q.exam_year,s.title")
    if df.empty: st.warning("No verified mappings yet. Map questions and mark only checked mappings as verified.")
    else:
        st.dataframe(df,use_container_width=True)
        topic=read("SELECT s.title,COUNT(*) AS question_count FROM question_topic_map m JOIN syllabus_nodes s USING(node_id) JOIN questions q USING(question_id) WHERE m.review_status='verified' GROUP BY s.node_id ORDER BY question_count DESC")
        st.bar_chart(topic.set_index("title"))
elif page=="Learning tracker":
    nodes=read("SELECT node_id,title FROM syllabus_nodes ORDER BY title")
    with st.form("learning_add"):
        item_id=st.text_input("Learning item ID")
        node=st.selectbox("Related syllabus node",[""]+nodes.node_id.tolist()) if not nodes.empty else ""
        typ=st.selectbox("Type",["notes","flashcards","MCQ practice","Mains answer","revision task","other"])
        title=st.text_input("Title")
        content=st.text_area("Notes / task details")
        if st.form_submit_button("Save learning item"):
            try:
                execute("INSERT INTO learning_items(item_id,node_id,item_type,title,content) VALUES(?,?,?,?,?)",(item_id,node or None,typ,title,content))
                st.success("Learning item saved.")
            except Exception as ex: st.error(str(ex))
    st.dataframe(read("SELECT * FROM learning_items ORDER BY updated_at DESC"),use_container_width=True)
elif page=="Performance":
    qs=read("SELECT question_id,question_text FROM questions ORDER BY exam_year DESC")
    with st.form("attempt_add"):
        aid=st.text_input("Attempt ID")
        qid=st.selectbox("Question ID",[""]+qs.question_id.tolist()) if not qs.empty else ""
        result=st.selectbox("Result",["Correct","Incorrect","Skipped"])
        seconds=st.number_input("Time taken (seconds)",min_value=0,value=0)
        confidence=st.slider("Confidence before checking",1,5,3)
        error=st.selectbox("Error category",["none","concept gap","fact recall","misread question","elimination error","guessing","time pressure","other"])
        reflection=st.text_area("What did you learn?")
        if st.form_submit_button("Record attempt"):
            try:
                execute("INSERT INTO learner_attempts(attempt_id,question_id,attempted_at,is_correct,time_seconds,confidence,error_category,reflection) VALUES(?,?,?,?,?,?,?,?)",(aid,qid or None,datetime.datetime.now(datetime.timezone.utc).isoformat(),1 if result=="Correct" else 0 if result=="Incorrect" else None,int(seconds),confidence,error,reflection))
                st.success("Attempt recorded.")
            except Exception as ex: st.error(str(ex))
    st.dataframe(read("SELECT * FROM learner_attempts ORDER BY attempted_at DESC"),use_container_width=True)
