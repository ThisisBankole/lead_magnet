# Framework: streamlit
import os
from typing import Any, Dict, List

import plotly.graph_objects as go
import requests
import streamlit as st

from api_client import calculate, check_health, submit_lead

API_BASE = os.getenv("API_BASE_URL", "http://backend:8000")

COLORS = {
    "primary": "#1B3A6B",
    "accent": "#2A9D8F",
    "danger": "#E63946",
    "warning": "#E9C46A",
    "success": "#2A9D8F",
    "background": "#F4F6F8",
    "text": "#1A1A2E",
}
FONT = "Inter"

INPUT_FIELDS = [
    {
        "key": "active_clients",
        "label": "How many active clients are you managing right now?",
        "min": 0,
        "max": 500,
        "step": 1,
    },
    {
        "key": "documents_per_client",
        "label": "How many documents does a typical client need to submit?",
        "min": 1,
        "max": 100,
        "step": 1,
    },
    {
        "key": "followup_emails_per_client",
        "label": "How many follow-up emails do you typically send per client?",
        "min": 0,
        "max": 20,
        "step": 1,
    },
]
SELECT_FIELDS = [
    {
        "key": "request_method",
        "label": "How do you usually request documents from clients?",
        "options": [
            "Email with a list",
            "Phone call then email",
            "Shared folder",
            "Portal",
            "Other",
        ],
    },
    {
        "key": "missing_doc_visibility",
        "label": "How do clients know which documents are still missing?",
        "options": [
            "They reply and ask",
            "We email them manually",
            "We track it internally only",
            "They can see it in one place",
            "Other",
        ],
    },
    {
        "key": "confirmation_when_received",
        "label": "Do clients get confirmation when a document is received?",
        "options": ["Yes", "No"],
    },
    {
        "key": "email_threads_per_client",
        "label": "How many separate email threads are usually involved per client?",
        "options": ["1", "2-3", "4-5", "6+"],
    },
    {
        "key": "incorrect_files_frequency",
        "label": "How often do clients send incorrect, incomplete, or duplicate files?",
        "options": ["Rarely", "Sometimes", "Often", "Very often"],
    },
    {
        "key": "status_update_requests",
        "label": "How often do clients ask for document status updates?",
        "options": ["Rarely", "Sometimes", "Often", "Very often"],
    },
    {
        "key": "single_place_visibility",
        "label": "Can clients see everything they still need to submit in one place?",
        "options": ["Yes", "No"],
    },
]
INPUT_SUBMISSION_LABEL = "Calculate My Friction Score"
FEATURE_STAGES = [
    "Initial Request",
    "Submission",
    "Confirmation",
    "Correction",
    "Completion",
]
CTA_PRE_COPY = {
    "LOW": "You already operate with low friction — keep optimizing with a quick demo.",
    "MODERATE": "Momentum is building. Capture the next insights before friction grows.",
    "HIGH": "Clarity is slipping. Let’s align your process with a focused walkthrough.",
    "CRITICAL": "Major friction is costing trust. We need to move fast together.",
}
CTA_POST_COPY = {
    "LOW": "Keep friction from creeping up by locking in your efficient workflow with us.",
    "MODERATE": "A short call helps you prioritise the fixes that matter most.",
    "HIGH": "Book a demo to stop confusion and reduce follow-ups in one session.",
    "CRITICAL": "We can redesign this before it damages client relationships further.",
}
CTA_URL = "orangey.co"
CTA_LABEL = "Book a demo"
SEGMENT_COLORS = {
    "LOW": COLORS["success"],
    "MODERATE": COLORS["warning"],
    "HIGH": COLORS["warning"],
    "CRITICAL": COLORS["danger"],
}


def init_session_state() -> None:
    defaults = {
        "gate_state": "input",
        "result": {},
        "result_segment": "",
        "result_score": None,
        "lead_email": "",
        "email_error": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def apply_font() -> None:
    st.markdown(
        f'<link href="https://fonts.googleapis.com/css2?family={FONT.replace(" ", "+")}:wght@400;600;700&display=swap" rel="stylesheet">',
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="Email-to-Client Friction Scorecard", page_icon="📧")
    apply_font()
    init_session_state()

    try:
        check_health(API_BASE)
    except requests.RequestException:
        st.error("We couldn't reach the scoring service. Try again later.")
        return

    st.title("Calculate Your Email-to-Client Friction Score — See Exactly Where Delays and Confusion Arise")
    st.caption(
        "Enter key info about your document emails and get your instant Client Friction Score free — then unlock a full, personalised breakdown with clear friction points and improvement steps."
    )

    gate_state = st.session_state.get("gate_state")
    if gate_state == "input":
        render_input_state()
    elif gate_state == "teaser":
        render_teaser_state()
    elif gate_state == "full_result":
        render_full_result_state()


def inputs_complete(inputs: Dict[str, Any]) -> bool:
    for value in inputs.values():
        if value is None:
            return False
        if isinstance(value, str) and not value.strip():
            return False
    return True


def render_input_state() -> None:
    with st.form("input_form"):
        inputs: Dict[str, Any] = {}
        for field in INPUT_FIELDS:
            inputs[field["key"]] = st.number_input(
                field["label"],
                min_value=field["min"],
                max_value=field["max"],
                value=field["min"],
                step=field["step"],
            )
        for field in SELECT_FIELDS:
            inputs[field["key"]] = st.selectbox(field["label"], field["options"])

        if st.form_submit_button(INPUT_SUBMISSION_LABEL):
            if not inputs_complete(inputs):
                st.error("Please complete every question before we calculate your score.")
                return
            try:
                payload = calculate(API_BASE, inputs)
                st.session_state.result = payload
                st.session_state.result_segment = payload.get("result_segment", "")
                st.session_state.result_score = payload.get("result_score")
                st.session_state.gate_state = "teaser"
                st.rerun()
            except requests.RequestException:
                st.error("We couldn't calculate your score. Please try again.")


def render_teaser_state() -> None:
    result = st.session_state.result
    render_teaser_content(result, locked=True)
    render_email_gate()


def render_full_result_state() -> None:
    result = st.session_state.result
    render_teaser_content(result, locked=False)
    render_full_results(result)


def render_teaser_content(result: Dict[str, Any], locked: bool) -> None:
    score = result.get("result_score") or 0
    segment = result.get("result_segment", "")
    monthly = result.get("monthly_burden", 0)
    highlight = result.get("highlights", ["We surface the biggest bottleneck."])[0]

    with st.container():
        st.markdown("---")
        st.subheader("Instant Verdict")
        col1, col2, col3 = st.columns(3)
        col1.metric(label="Client Friction Score", value=f"{score:.0f}")
        col2.metric(label="Avoidable emails/mo", value=f"{monthly}")
        col3.metric(label="Result band", value=segment)
        st.markdown(f"**Top friction point:** {highlight}")
        st.markdown("*Partial journey map — remaining stages are locked until you unlock the full report.*")
        render_journey_map(result, teaser_only=True)
        if locked:
            render_lock_card()


def render_lock_card() -> None:
    st.markdown(
        "<div style='border-radius:16px;padding:20px;background:#dfe4ea;color:#1A1A2E;'>"
        "<strong style='font-size:18px;'>🔒 Full breakdown locked</strong><br>"
        "Unlock the remaining journey stages, top friction points, and personalised fixes by entering your email below."
        "</div>",
        unsafe_allow_html=True,
    )


def render_email_gate() -> None:
    st.divider()
    st.markdown("### 🔒 Unlock Your Full Report")
    if st.session_state.email_error:
        st.error(st.session_state.email_error)
        st.caption("Try again.")
        st.session_state.email_error = None

    with st.form("email_gate"):
        email = st.text_input("Your email address")
        first_name = st.text_input("First name (optional)")
        if st.form_submit_button("Unlock Full Report →"):
            if not email or "@" not in email:
                st.session_state.email_error = "Please enter a valid email address."
                return
            payload = {
                "email": email,
                "first_name": first_name,
                "result_segment": st.session_state.get("result_segment", ""),
                "result_score": st.session_state.get("result_score"),
                "result_payload": st.session_state.get("result", {}),
            }
            try:
                response = submit_lead(API_BASE, payload)
            except requests.RequestException:
                st.session_state.email_error = "We couldn't reach the email service. Please try again."
                st.session_state.gate_state = "teaser"
                st.rerun()
                return

            if not response.get("success"):
                st.session_state.email_error = response.get("error", "We couldn't unlock your report.")
                st.session_state.gate_state = "teaser"
                st.rerun()
                return

            st.session_state.lead_email = email
            st.session_state.gate_state = "full_result"
            st.rerun()


def render_full_results(result: Dict[str, Any]) -> None:
    score = result.get("result_score") or 0
    segment = result.get("result_segment", "")
    monthly = result.get("monthly_burden", 0)
    baseline = result.get("baseline_burden", 0)

    with st.container():
        st.markdown("---")
        st.subheader("Full Breakdown")
        col1, col2, col3 = st.columns(3)
        col1.metric("Client Friction Score", f"{score:.0f}", delta="0-100 scale", delta_color="normal")
        col2.metric("Avoidable emails/mo", f"{monthly}", delta=f"Baseline {baseline}")
        col3.metric("Result band", segment)
        render_score_gauge(score, segment)
        render_top_friction_chart(result)
        render_stage_explanation(result)
        render_recommendations(result)
        render_comparison_line(result)
        render_conversion_cta()


def render_score_gauge(score: float, segment: str) -> None:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"font": {"size": 36, "color": COLORS["text"]}},
            gauge={
                "axis": {"range": [0, 100], "tickfont": {"color": COLORS["text"]}},
                "bar": {"color": SEGMENT_COLORS.get(segment, COLORS["accent"])},
                "steps": [
                    {"range": [0, 24], "color": COLORS["success"]},
                    {"range": [25, 49], "color": COLORS["warning"]},
                    {"range": [50, 74], "color": COLORS["warning"]},
                    {"range": [75, 100], "color": COLORS["danger"]},
                ],
            },
            domain={"x": [0, 1], "y": [0, 1]},
            title={"text": "Client Friction Score", "font": {"size": 24}},
        )
    )
    fig.update_layout(
        paper_bgcolor=COLORS["background"],
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=COLORS["text"]),
        margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_top_friction_chart(result: Dict[str, Any]) -> None:
    breakdown = result.get("friction_breakdown", {})
    items = sorted(breakdown.items(), key=lambda item: item[1], reverse=True)
    top_items = items[:3]
    if not top_items:
        st.info("We need your inputs to surface the biggest friction points.")
        return
    fig = go.Figure(
        go.Bar(
            x=[value for _, value in top_items],
            y=[key.replace("_", " ").title() for key, _ in top_items],
            orientation="h",
            marker_color=[
                COLORS["danger"] if value >= 15 else COLORS["warning"] if value >= 8 else COLORS["success"]
                for _, value in top_items
            ],
        )
    )
    fig.update_layout(
        title="Top friction points",
        xaxis_title="Points",
        paper_bgcolor=COLORS["background"],
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=COLORS["text"], size=12),
        margin=dict(t=40, l=0, r=0, b=0),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_stage_explanation(result: Dict[str, Any]) -> None:
    breakdown = result.get("friction_breakdown", {})
    descriptions = [
        (
            "Initial Request",
            "request_method",
            "How you reach out to clients determines their first impression.",
        ),
        (
            "Submission",
            "missing_doc_visibility",
            "Clear visibility keeps clients honest and reduces follow-ups.",
        ),
        (
            "Confirmation",
            "confirmation_when_received",
            "Acknowledging receipt removes doubt.",
        ),
        (
            "Correction",
            "incorrect_files_frequency",
            "Mistakes here multiply the back-and-forth.",
        ),
        (
            "Completion",
            "status_update_requests",
            "Status updates cap a smooth finish.",
        ),
    ]
    st.markdown("### Stage-by-stage insight")
    for stage, key, copy in descriptions:
        value = breakdown.get(key, 0)
        with st.container():
            col1, col2 = st.columns([1, 3])
            col1.metric(stage, f"{value} pts")
            col2.markdown(copy)


def render_recommendations(result: Dict[str, Any]) -> None:
    multipliers = result.get("multipliers", {})
    callouts: List[str] = []
    for label in multipliers:
        callouts.append(label)
    message = (
        "Focusing on "
        + (", ".join(callouts) if callouts else "missing document visibility and confirmation")
        + " will shrink your avoidable email burden."
    )
    st.markdown("### Personalised recommendations")
    st.markdown(message)


def render_comparison_line(result: Dict[str, Any]) -> None:
    monthly = result.get("monthly_burden", 0)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=["Current", "Optimised"],
            y=[monthly, max(monthly - 20, 0)],
            fill="tozeroy",
            line_color=COLORS["primary"],
            mode="lines+markers",
        )
    )
    fig.update_layout(
        title="Benchmark: your current friction vs. optimised process",
        paper_bgcolor=COLORS["background"],
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=COLORS["text"]),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_journey_map(result: Dict[str, Any], teaser_only: bool) -> None:
    breakdown = result.get("friction_breakdown", {})
    journey_values = [
        breakdown.get("request_method", 0),
        breakdown.get("missing_doc_visibility", 0),
        breakdown.get("confirmation_when_received", 0),
        breakdown.get("incorrect_files_frequency", 0),
        breakdown.get("status_update_requests", 0),
    ]
    stages = FEATURE_STAGES if not teaser_only else FEATURE_STAGES[:2]
    x = list(range(len(stages)))
    y = journey_values[: len(stages)]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers",
            line=dict(color=COLORS["accent"] if not teaser_only else COLORS["warning"], width=4),
            marker=dict(size=16, color=COLORS["accent"] if not teaser_only else COLORS["warning"]),
            hoverinfo="text",
            hovertext=[f"{stage}: {value} pts" for stage, value in zip(stages, y)],
        )
    )
    fig.update_layout(
        title="Client journey",
        xaxis=dict(tickvals=x, ticktext=stages),
        yaxis=dict(title="Friction points"),
        paper_bgcolor=COLORS["background"],
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=COLORS["text"]),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_conversion_cta() -> None:
    segment = st.session_state.get("result_segment", "")
    st.markdown("---")
    st.markdown("### Ready to take the next step?")
    if segment:
        st.markdown(CTA_PRE_COPY.get(segment, ""))
    st.link_button(
        label=CTA_LABEL,
        url=CTA_URL or "#",
        type="primary",
        use_container_width=True,
    )
    if segment:
        st.markdown(CTA_POST_COPY.get(segment, ""))


if __name__ == "__main__":
    main()
