
import streamlit as st
import pandas as pd

from agent import TestCaseAgent, AgentError
from database import (
    init_db,
    save_run,
    list_runs,
    get_run,
    update_test_case,
    delete_test_case,
    delete_run
)
from export_utils import to_csv_bytes


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="TestPilot AI | Test Case Generator",
    page_icon="🧪",
    layout="wide"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1440px;
}

.hero {
    padding: 1.6rem 1.8rem;
    border-radius: 18px;
    background: linear-gradient(120deg,#101d35,#183b59);
    color: white;
    margin-bottom: 1.2rem;
}

.hero h1 {
    font-size: 2.2rem;
    margin: 0 0 .4rem 0;
    color: white;
}

.hero p {
    color: #d8e7f4;
    margin: 0;
    font-size: 1.02rem;
}

div[data-testid="stMetric"] {
    background: #f5f8fc;
    border: 1px solid #e5edf5;
    padding: .8rem;
    border-radius: 12px;
}

.small-note {
    color: #667085;
    font-size: .88rem;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

init_db()


# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

if "cases" not in st.session_state:
    st.session_state.cases = []

if "requirement" not in st.session_state:
    st.session_state.requirement = ""

if "analysis" not in st.session_state:
    st.session_state.analysis = {}

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Generate & review"

# Restore navigation before creating the navigation widget.
if "pending_active_tab" in st.session_state:
    st.session_state.active_tab = st.session_state.pop(
        "pending_active_tab"
    )

# Restore requirement before creating its text-area widget.
if "pending_requirement" in st.session_state:
    st.session_state.requirement = st.session_state.pop(
        "pending_requirement"
    )


# ==================================================
# HEADER
# ==================================================

st.markdown("""
<div class="hero">
    <h1>🧪 TestPilot AI</h1>
    <p>
        Agentic AI test design — turn plain-language
        requirements into reviewable, structured QA test cases.
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR SETTINGS
# ==================================================

with st.sidebar:

    st.header("⚙️ Local AI settings")

    model = st.text_input(
        "Ollama model",
        value="qwen2.5:1.5b"
    )

    base_url = st.text_input(
        "Ollama URL",
        value="http://localhost:11434"
    )

    max_cases = st.slider(
        "Maximum test cases",
        4,
        30,
        8
    )

    st.caption("Runs locally through Ollama.")

    st.divider()

    st.markdown("**Quick setup**")

    st.code(
        "ollama pull qwen2.5:1.5b",
        language="bash"
    )


# ==================================================
# PERSISTENT NAVIGATION
# ==================================================

navigation_options = [
    "Generate & review",
    "Saved history",
    "Viva / setup guide"
]

selected_tab = st.radio(
    "Navigation",
    navigation_options,
    horizontal=True,
    key="active_tab",
    label_visibility="collapsed"
)

st.divider()


# ==================================================
# TAB 1: GENERATE AND REVIEW
# ==================================================

if selected_tab == "Generate & review":

    st.header("✨ Generate and review test cases")

    left, right = st.columns([1.45, 1])

    with left:

        st.subheader("1. Describe the feature")

        requirement = st.text_area(
            "Software requirement",
            key="requirement",
            height=190,
            placeholder=(
                "Example: A registered user can sign in "
                "using their email address and password."
            )
        )

        generate = st.button(
            "🚀 Generate test cases",
            type="primary",
            use_container_width=True
        )

    with right:

        st.subheader("Agent workflow")

        st.markdown("""
        1. **Understand** — summarize the feature.
        2. **Select** — identify positive, negative and edge scenarios.
        3. **Generate** — create structured test cases.
        4. **Validate** — check JSON structure and required fields.
        5. **Review** — allow human editing and approval.
        """)

        st.info(
            "AI-generated test cases should be reviewed "
            "before actual testing."
        )


    # --------------------------------------------------
    # GENERATION LOGIC
    # --------------------------------------------------

    if generate:

        if not requirement.strip():

            st.warning(
                "Please enter a software requirement."
            )

        elif len(requirement.strip()) < 20:

            st.warning(
                "Please enter a more detailed requirement."
            )

        else:

            with st.spinner(
                f"Generating test cases using {model}..."
            ):

                try:

                    agent = TestCaseAgent(
                        model=model,
                        base_url=base_url
                    )

                    result = agent.generate(
                        requirement.strip(),
                        max_cases=max_cases
                    )

                    st.session_state.cases = result["test_cases"]

                    st.session_state.analysis = result["analysis"]

                    st.success(
                        f"Successfully generated "
                        f"{len(result['test_cases'])} test cases."
                    )

                except AgentError as exc:

                    st.error(str(exc))

                except Exception as exc:

                    st.error(
                        f"Unexpected error: {exc}"
                    )


    # --------------------------------------------------
    # AGENT ANALYSIS
    # --------------------------------------------------

    if st.session_state.analysis:

        st.divider()

        st.subheader("2. Agent understanding")

        analysis = st.session_state.analysis

        c1, c2 = st.columns(2)

        with c1:

            st.markdown("**Feature summary**")

            st.write(
                analysis.get("feature_summary", "—")
            )

            st.markdown("**Key requirements**")

            for item in analysis.get(
                "key_requirements", []
            ):

                st.markdown(f"- {item}")

        with c2:

            st.markdown("**Selected categories**")

            categories = analysis.get(
                "selected_categories", []
            )

            st.write(
                ", ".join(categories)
                if categories else "—"
            )

            st.markdown("**Assumptions**")

            assumptions = analysis.get(
                "assumptions", []
            )

            if assumptions:

                for item in assumptions:

                    st.markdown(f"- {item}")

            else:

                st.write("No assumptions identified.")


    # --------------------------------------------------
    # TEST CASE REVIEW
    # --------------------------------------------------

    if st.session_state.cases:

        st.divider()

        st.subheader("3. Review and manage test cases")

        cases = st.session_state.cases

        high = sum(
            c["priority"] == "High" for c in cases
        )

        medium = sum(
            c["priority"] == "Medium" for c in cases
        )

        low = sum(
            c["priority"] == "Low" for c in cases
        )

        m1, m2, m3, m4 = st.columns(4)

        m1.metric("Total cases", len(cases))
        m2.metric("High priority", high)
        m3.metric("Medium priority", medium)
        m4.metric("Low priority", low)


        # --------------------------------------------------
        # TEST CASE TABLE
        # --------------------------------------------------

        display_rows = []

        for c in cases:

            display_rows.append({
                "ID": c["id"],
                "Category": c["category"],
                "Scenario": c["title"],
                "Priority": c["priority"],
                "Expected result": c["expected_result"]
            })

        st.dataframe(
            pd.DataFrame(display_rows),
            use_container_width=True,
            hide_index=True
        )


        # --------------------------------------------------
        # EDIT TEST CASE
        # --------------------------------------------------

        with st.expander("✏️ Edit an individual test case"):

            ids = [
                c["id"] for c in cases
            ]

            selected_id = st.selectbox(
                "Choose test case",
                ids
            )

            selected = next(
                c for c in cases
                if c["id"] == selected_id
            )

            with st.form(f"edit_{selected_id}"):

                title = st.text_input(
                    "Title",
                    value=selected["title"]
                )

                category = st.selectbox(
                    "Category",
                    ["Positive", "Negative", "Edge"],
                    index=[
                        "Positive",
                        "Negative",
                        "Edge"
                    ].index(selected["category"])
                )

                priority = st.selectbox(
                    "Priority",
                    ["High", "Medium", "Low"],
                    index=[
                        "High",
                        "Medium",
                        "Low"
                    ].index(selected["priority"])
                )

                preconditions = st.text_area(
                    "Preconditions",
                    value=selected["preconditions"]
                )

                steps = st.text_area(
                    "Test steps (one per line)",
                    value="\n".join(selected["steps"])
                )

                test_data = st.text_area(
                    "Test data",
                    value=selected["test_data"]
                )

                expected = st.text_area(
                    "Expected result",
                    value=selected["expected_result"]
                )

                save_edit = st.form_submit_button(
                    "Save changes",
                    type="primary"
                )

                if save_edit:

                    if not title.strip():
                        st.error("Title cannot be empty.")

                    elif not expected.strip():
                        st.error("Expected result cannot be empty.")

                    elif not test_data.strip():
                        st.error("Test data cannot be empty.")

                    elif not any(
                        s.strip() for s in steps.splitlines()
                    ):
                        st.error("At least one test step is required.")

                    else:

                        selected.update({
                            "title": title.strip(),
                            "category": category,
                            "priority": priority,
                            "preconditions": preconditions.strip(),
                            "steps": [
                                s.strip()
                                for s in steps.splitlines()
                                if s.strip()
                            ],
                            "test_data": test_data.strip(),
                            "expected_result": expected.strip()
                        })

                        st.session_state.cases = cases

                        st.success(
                            f"{selected_id} updated successfully."
                        )

                        st.rerun()


        # --------------------------------------------------
        # DELETE TEST CASE
        # --------------------------------------------------

        with st.popover(
            "🗑️ Delete a test case",
            use_container_width=True
        ):

            delete_id = st.selectbox(
                "Select case to delete",
                [c["id"] for c in cases],
                key="delete_case_id"
            )

            if st.button(
                "Confirm delete",
                key="confirm_delete_case"
            ):

                st.session_state.cases = [
                    c for c in st.session_state.cases
                    if c["id"] != delete_id
                ]

                st.success(
                    f"{delete_id} deleted successfully."
                )

                st.rerun()


        # --------------------------------------------------
        # SAVE TO HISTORY
        # --------------------------------------------------

        col_save, col_csv = st.columns(2)

        with col_save:

            if st.button(
                "💾 Save to history",
                type="primary",
                use_container_width=True
            ):

                try:

                    run_id = save_run(
                        st.session_state.requirement,
                        st.session_state.analysis,
                        st.session_state.cases,
                        model
                    )

                    st.success(
                        f"Saved successfully. Run #{run_id}"
                    )

                except Exception as exc:

                    st.error(
                        f"Could not save: {exc}"
                    )


        # --------------------------------------------------
        # CSV EXPORT
        # --------------------------------------------------

        with col_csv:

            st.download_button(
                "⬇️ Download CSV",
                data=to_csv_bytes(st.session_state.cases),
                file_name="test_cases.csv",
                mime="text/csv",
                use_container_width=True
            )


        st.caption(
            "AI-generated test cases are drafts. "
            "Review them before actual execution."
        )


# ==================================================
# TAB 2: SAVED HISTORY
# ==================================================

elif selected_tab == "Saved history":

    st.header("🗂️ Previously saved generations")

    try:

        runs = list_runs()

    except Exception as exc:

        st.error(
            f"Could not load history: {exc}"
        )

        runs = []


    if not runs:

        st.info(
            "No saved runs yet. Generate test cases "
            "and select Save to history."
        )

    else:

        for run in runs:

            label = (
                f"Run #{run['id']} | "
                f"{run['created_at']} | "
                f"{run['case_count']} cases | "
                f"{run['requirement'][:65]}"
            )

            with st.expander(label):

                # Retrieve saved data before using it.
                saved = get_run(run["id"])

                if saved is None:

                    st.warning(
                        "Could not retrieve this saved run."
                    )

                    continue

                st.markdown("**Requirement**")

                st.write(
                    saved["requirement"]
                )

                st.markdown(
                    f"**Model:** {saved.get('model_name') or 'Unknown'}"
                )

                saved_cases = saved["test_cases"]

                if saved_cases:

                    history_rows = []

                    for c in saved_cases:

                        history_rows.append({
                            "ID": c["id"],
                            "Category": c["category"],
                            "Scenario": c["title"],
                            "Priority": c["priority"],
                            "Expected result": c["expected_result"]
                        })

                    st.dataframe(
                        pd.DataFrame(history_rows),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.warning(
                        "This saved run contains no test cases."
                    )


                # ------------------------------------------
                # HISTORY ACTIONS
                # ------------------------------------------

                h1, h2 = st.columns(2)

                with h1:

                    st.download_button(
                        "⬇️ Download this run as CSV",
                        data=to_csv_bytes(saved_cases),
                        file_name=f"test_cases_run_{run['id']}.csv",
                        mime="text/csv",
                        key=f"history_csv_{run['id']}"
                    )

                with h2:

                    if st.button(
                        "📂 Load into editor",
                        key=f"load_{run['id']}",
                        use_container_width=True
                    ):

                        st.session_state.pending_requirement = (
                            saved["requirement"]
                        )

                        st.session_state.analysis = (
                            saved["analysis"]
                        )

                        st.session_state.cases = (
                            saved_cases
                        )

                        st.session_state.pending_active_tab = (
                            "Generate & review"
                        )

                        st.rerun()


                # ------------------------------------------
                # DELETE SAVED RUN
                # ------------------------------------------

                if st.button(
                    "🗑️ Delete saved run",
                    key=f"delete_run_{run['id']}"
                ):

                    try:

                        delete_run(run["id"])

                        st.success(
                            "Saved run deleted."
                        )

                        st.rerun()

                    except Exception as exc:

                        st.error(
                            f"Could not delete run: {exc}"
                        )


# ==================================================
# TAB 3: VIVA / SETUP GUIDE
# ==================================================

elif selected_tab == "Viva / setup guide":

    st.header("📘 Project setup and Viva guide")

    st.subheader("Run locally")

    st.code("""
# Create virtual environment
python -m venv .venv

# Activate on Windows PowerShell
.venv\\Scripts\\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Download local model
ollama pull qwen2.5:1.5b

# Start application
streamlit run app.py
""", language="bash")


    st.subheader("Project architecture")

    st.markdown("""
    - **app.py:** Streamlit user interface and workflow.
    - **agent.py:** Coordinates the local AI model.
    - **prompts.py:** Contains prompts for requirement analysis and generation.
    - **test_case_generator.py:** Parses and validates AI responses.
    - **database.py:** Stores and retrieves saved runs using SQLite.
    - **export_utils.py:** Exports test cases into CSV.
    """)


    st.subheader("Viva questions")

    with st.expander("1. What is the purpose of this project?"):

        st.write(
            "The project converts plain-language software "
            "requirements into structured positive, negative "
            "and edge test cases using a local AI model."
        )

    with st.expander("2. Why use Ollama?"):

        st.write(
            "Ollama allows us to run an LLM locally without "
            "depending on a hosted LLM API."
        )

    with st.expander("3. What is the role of LangChain?"):

        st.write(
            "LangChain connects the application to the local "
            "language model and manages prompt-based interactions."
        )

    with st.expander("4. Why SQLite?"):

        st.write(
            "SQLite provides persistent storage for generated "
            "test cases and saved generation history."
        )

    with st.expander("5. What are the limitations?"):

        st.write(
            "AI-generated results may contain errors. "
            "Human review is necessary. The project generates "
            "test cases but does not execute them against a real application."
        )


    st.subheader("Run automated tests")

    st.code(
        "python -m unittest discover -s tests -v",
        language="bash"
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "TestPilot AI | AI-powered software test case generation | "
    "Built with Python, Streamlit, LangChain, Ollama and SQLite"
)
