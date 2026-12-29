import os 
import pandas as pd
import streamlit as st
import plotly.express as px
from MainApp import StudentTrackerEngine


st.set_page_config(page_title="Stay Focal", page_icon="🎓", layout="wide")

DB_FILE = "student_db.csv"

@st.cache_resource
def load_engine():
    return StudentTrackerEngine()

engine = load_engine()

# 1. Permanent CSV Storage Load (Refresh par data safe rahega)
if "records" not in st.session_state:
    if os.path.exists(DB_FILE):
        st.session_state.records = pd.read_csv(DB_FILE).to_dict("records")
    else:
        st.session_state.records = []


st.sidebar.title("🎓 Stay focused")
mode = st.sidebar.radio("Navigation Mode:", ["Single User Dashboard", "Group / Class Analytics"])
st.sidebar.divider()

st.sidebar.subheader("Add New Test Score")
with st.sidebar.form("entry_form", clear_on_submit=True):
    name = st.text_input("Student Full Name eg(Raj gautam)")
    c_top1, c_top2 = st.columns(2)
    student_class = c_top1.number_input("Class", min_value=1, max_value=12, value=9)
    test_no = c_top2.number_input("Test No.", min_value=1, max_value=50, value=1)

    c1, c2 = st.columns(2)
    maths = c1.number_input("Maths", min_value=0, max_value=100)
    physics = c2.number_input("Physics", min_value=0, max_value=100)
    chemistry = c1.number_input("Chemistry", min_value=0, max_value=100)
    science = c2.number_input("Science", min_value=0, max_value=100)

    submitted = st.form_submit_button("Save & Generate Code", width= "stretch")

if submitted:
    if name.strip() == "":
        st.sidebar.error("Hey enter your Data first!")
    else:
        clean_name = name.strip()
        unique_code = engine.generate_unique_code(clean_name, int(student_class), st.session_state.records)
        avg_marks = round((maths + physics + chemistry + science) / 4, 2)

        st.session_state.records.append({
            "Code": unique_code,
            "Name": clean_name,
            "Class": int(student_class),
            "Test_No": int(test_no),
            "Maths": int(maths),
            "Physics": int(physics),
            "Chemistry": int(chemistry),
            "Science": int(science),
            "Average": avg_marks,
        })

        # Permanent CSV file 
        pd.DataFrame(st.session_state.records).to_csv(DB_FILE, index=False)
        st.sidebar.success(f"Saved😁! Unique Code: **{unique_code}**")

if st.session_state.records:
    full_df = pd.DataFrame(st.session_state.records)
    csv_bytes = full_df.to_csv(index=False).encode("utf-8")
    st.sidebar.download_button(
        label="📥 Download Full Report (CSV)",
        data=csv_bytes,
        file_name="student_performance_report.csv",
        mime="text/csv",
        width= "stretch",
    )
else:
    full_df = pd.DataFrame()

# 3. Main Header
st.title(" Stay focused in Study")
st.caption("Machine Learning Powered Progress Tracking, Next-Score Forecasting & Personalized Study Roadmap")

if mode == "Single User Dashboard":
    with st.container(border=True):
        search_code = st.text_input("Apna Unique Code Daal Kar Dashboard Kholein (Jaise: RAJ-9-482)").strip().upper()

    if not search_code:
        st.info("Privacy alert by RG. Firstly Enter your code OR create your New private Code")
    elif full_df.empty or search_code not in full_df["Code"].values:
        st.warning("Is code ka koi record nahi mila. Spelling check karein ya pehle sidebar se test marks add karein.")
    else:
        user_df = full_df[full_df["Code"] == search_code].sort_values("Test_No")
        latest = user_df.iloc[-1]

        st.success(f"Welcome back, **{latest['Name']}** (Class {latest['Class']}) — Total Tests Attempted: **{len(user_df)}**")


        with st.container(border=True):
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Latest Average", f"{latest['Average']}%")
            m2.metric("Strongest Subject", max(engine.subjects, key=lambda s: latest[s]))
            m3.metric("Focus Needed", min(engine.subjects, key=lambda s: latest[s]))
            target_marks = m4.number_input("Apna Target Set Karein", min_value=40, max_value=100)

        # Clean Tabs (No Long Scrolling)
        tab1, tab2, tab3 = st.tabs(["Progress & AI Prediction", "Smart Study To-Do", "Raw Test History"])

        with tab1 : 
            col_graph, col_pred = st.columns([2.2, 1])

            with col_graph:
                with st.container(border= True):
                    st.subheader('Activity Graph')
                    fig_line = px.line(
                        user_df, 
                        x= "Test_No",
                        y=["Maths", "Physics", "Chemistry", "Science", "Average"],
                        markers=True,
                        line_shape="spline",
                        labels={"value": "Marks", "Test_No": "Test Number", "variable": "Subject"},
                    )

                    fig_line.update_layout(
                        template="plotly_dark",
                        yaxis_range=[0, 105],
                        hovermode="x unified",
                        margin=dict(l=20, r=20, t=30, b=20),
                        )
                
            st.plotly_chart(fig_line, width= "stretch")

            with col_pred:
                with st.container(border=True):
                    st.subheader("AI Next Test Forecast")
                    if len(user_df) < 2:
                        st.warning("AI Prediction ke liye kam se kam 2 tests ka data chahiye.")
                    else:
                        predicted_score = engine.predict_next_test(user_df)
                        st.metric(
                            label=f"Predicted Test #{int(latest['Test_No']) + 1} Average",
                            value=f"{predicted_score}%",
                            delta=round(predicted_score - latest["Average"], 2),
                        )
                        st.caption("hamara Automatics prediction yaha linear regression ka use kar hai ")


        with tab2:
            with st.container(border=True):
                st.subheader(f"🎯 Target {target_marks}% Ke Liye Personalized Study Plan")
                todo_items = engine.build_study_todo(latest, int(target_marks))
                for idx, task in enumerate(todo_items):
                    st.checkbox(task, key=f"todo_{search_code}_{target_marks}_{idx}")

        with tab3:
            with st.container(border=True):
                st.subheader("Complete Test Records")
                st.dataframe(user_df, width= "stretch", hide_index=True)

else:
    if full_df.empty:
        st.info("Abhi class mein koi student data nahi hai. Left sidebar se kam se kam 3 students ke marks add karein.")
    else:
        class_df = full_df.sort_values("Test_No").groupby("Code", as_index=False).last()

        if len(class_df) < 3:
            st.warning(f" hamare AI Grouping ke liye kam se kam (3 alag students) chahiye ! Abhi: {len(class_df)}).")
            st.dataframe(class_df, width= "stretch", hide_index=True)
        else:
            clustered_df = engine.cluster_students(class_df)

            with st.container(border=True):
                g1, g2, g3 = st.columns(3)
                g1.metric("Strong Students", int((clustered_df["Group"] == "Strong").sum()))
                g2.metric("Average Students", int((clustered_df["Group"] == "Average").sum()))
                g3.metric("Need Help", int((clustered_df["Group"] == "Need Help").sum()))

            with st.container(border=True):
                st.subheader("🏫 Class ML Segmentation (K-Means Clustering)")
                fig_scatter = px.scatter(
                    clustered_df,
                    x="Maths",
                    y="Average",
                    color="Group",
                    size="Average",
                    hover_name="Name",
                    hover_data=["Class", "Code", "Physics", "Chemistry", "Science"],
                    color_discrete_map={"Strong": "#00C896", "Average": "#F1C40F", "Need Help": "#E74C3C"},
                )
                fig_scatter.update_layout(
                    template="plotly_dark",
                    xaxis_range=[0, 105],
                    yaxis_range=[0, 105],
                    margin=dict(l=20, r=20, t=30, b=20),
                    )
                st.plotly_chart(fig_scatter, width="stretch")

            with st.container(border= True):
                st.dataframe(
                    clustered_df, 
                    width="stretch" ,
                    hide_index= True,
                )
