import streamlit as st
import os
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backend'))

from agents.data_agent import DataAgent
from agents.score_agent import ScoreAgent
from agents.monitor_agent import MonitorAgent
from agents.comms_agent import CommsAgent
from agents.human_review_agent import HumanReviewAgent

st.set_page_config(
    page_title="Supplier Risk Monitoring",
    page_icon="📊",
    layout="wide"
)

@st.cache_resource
def get_agents():
    return {
        'data': DataAgent(),
        'score': ScoreAgent(),
        'monitor': MonitorAgent(),
        'comms': CommsAgent(),
        'review': HumanReviewAgent()
    }

agents = get_agents()

st.title("📊 Supplier Risk Monitoring Dashboard")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Dashboard", "Suppliers", "Alerts", "Reports", "Admin"
])

with tab1:
    st.header("Overview")

    col1, col2, col3, col4 = st.columns(4)

    suppliers = agents['data'].fetch_suppliers()
    active_suppliers = [s for s in suppliers if s.get('status') == 'active']

    alerts = agents['monitor'].get_active_alerts()
    critical_alerts = [a for a in alerts if a.get('severity') == 'Critical']

    with col1:
        st.metric("Total Suppliers", len(suppliers))

    with col2:
        st.metric("Active Suppliers", len(active_suppliers))

    with col3:
        st.metric("Active Alerts", len(alerts))

    with col4:
        st.metric("Critical Alerts", len(critical_alerts))

    st.subheader("Risk Distribution")

    if suppliers:
        risk_data = {'Low': 0, 'Medium': 0, 'High': 0, 'Unknown': 0}

        for supplier in suppliers:
            history = agents['score'].get_risk_history(supplier['id'], limit=1)
            if history:
                risk_level = history[0]['risk_level']
                risk_data[risk_level] += 1
            else:
                risk_data['Unknown'] += 1

        fig = px.pie(
            values=list(risk_data.values()),
            names=list(risk_data.keys()),
            title="Supplier Risk Levels",
            color_discrete_map={
                'Low': '#10b981',
                'Medium': '#f59e0b',
                'High': '#ef4444',
                'Unknown': '#9ca3af'
            }
        )
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Recent Alerts")
        if alerts:
            for alert in alerts[:5]:
                severity_color = {
                    'Critical': '🔴',
                    'High': '🟠',
                    'Medium': '🟡',
                    'Low': '🟢'
                }
                st.write(f"{severity_color.get(alert['severity'], '⚪')} **{alert['severity']}**: {alert['message']}")
        else:
            st.info("No active alerts")

    with col2:
        st.subheader("Quick Actions")
        if st.button("🔄 Run Monitoring", use_container_width=True):
            with st.spinner("Monitoring suppliers..."):
                result = agents['monitor'].monitor_suppliers()
                if result['success']:
                    st.success(f"Monitored {result['suppliers_monitored']} suppliers. Generated {result['alerts_generated']} alerts.")
                else:
                    st.error(f"Error: {result.get('error')}")

        if st.button("🎯 Score All Suppliers", use_container_width=True):
            with st.spinner("Scoring suppliers..."):
                result = agents['score'].batch_score()
                st.success(f"Scored {result['successful']} of {result['total']} suppliers")

        if st.button("🧠 Train ML Model", use_container_width=True):
            with st.spinner("Training model..."):
                result = agents['score'].train_model()
                if result['success']:
                    st.success(result['message'])
                else:
                    st.error(result.get('error'))

with tab2:
    st.header("Supplier Management")

    search_col, filter_col1, filter_col2 = st.columns([2, 1, 1])

    with search_col:
        search_term = st.text_input("🔍 Search suppliers", "")

    with filter_col1:
        countries = list(set([s.get('country', 'Unknown') for s in suppliers]))
        selected_country = st.selectbox("Country", ["All"] + countries)

    with filter_col2:
        statuses = ['All', 'active', 'inactive']
        selected_status = st.selectbox("Status", statuses)

    filtered_suppliers = suppliers

    if selected_country != "All":
        filtered_suppliers = [s for s in filtered_suppliers if s.get('country') == selected_country]

    if selected_status != "All":
        filtered_suppliers = [s for s in filtered_suppliers if s.get('status') == selected_status]

    if search_term:
        filtered_suppliers = [
            s for s in filtered_suppliers
            if search_term.lower() in s.get('supplier_name', '').lower() or
               search_term.lower() in s.get('supplier_code', '').lower()
        ]

    st.write(f"Showing {len(filtered_suppliers)} suppliers")

    if filtered_suppliers:
        for supplier in filtered_suppliers[:20]:
            with st.expander(f"{supplier.get('supplier_name')} ({supplier.get('supplier_code')})"):
                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"**Country:** {supplier.get('country', 'N/A')}")
                    st.write(f"**Industry:** {supplier.get('industry', 'N/A')}")
                    st.write(f"**Status:** {supplier.get('status', 'N/A')}")

                with col2:
                    metrics = {
                        'Financial Score': supplier.get('financial_score', 0),
                        'Delivery Performance': supplier.get('delivery_performance', 0),
                        'Compliance Score': supplier.get('compliance_score', 0),
                        'ESG Score': supplier.get('esg_score', 0),
                        'Market Reputation': supplier.get('market_reputation', 0)
                    }

                    for metric, value in metrics.items():
                        st.write(f"**{metric}:** {value:.2f}/100")

                history = agents['score'].get_risk_history(supplier['id'], limit=1)
                if history:
                    latest = history[0]
                    risk_colors = {'Low': '🟢', 'Medium': '🟡', 'High': '🔴'}
                    st.write(f"**Current Risk Level:** {risk_colors.get(latest['risk_level'], '⚪')} {latest['risk_level']}")

                action_col1, action_col2 = st.columns(2)

                with action_col1:
                    if st.button(f"📊 Score", key=f"score_{supplier['id']}"):
                        result = agents['score'].score_supplier(supplier['id'])
                        if result['success']:
                            st.success(f"Risk Level: {result['risk_level']}")
                        else:
                            st.error(result.get('error'))

                with action_col2:
                    if st.button(f"📄 Report", key=f"report_{supplier['id']}"):
                        report = agents['comms'].generate_supplier_report(supplier['id'])
                        if report['success']:
                            st.json(report['report'])

with tab3:
    st.header("Alert Management")

    severity_filter = st.selectbox("Filter by Severity", ["All", "Critical", "High", "Medium", "Low"])

    if severity_filter == "All":
        filtered_alerts = alerts
    else:
        filtered_alerts = [a for a in alerts if a.get('severity') == severity_filter]

    st.write(f"Showing {len(filtered_alerts)} alerts")

    if filtered_alerts:
        for alert in filtered_alerts:
            severity_emoji = {
                'Critical': '🔴',
                'High': '🟠',
                'Medium': '🟡',
                'Low': '🟢'
            }

            with st.container():
                col1, col2 = st.columns([4, 1])

                with col1:
                    st.write(f"{severity_emoji.get(alert['severity'], '⚪')} **{alert['severity']}** - {alert['alert_type']}")
                    st.write(alert['message'])
                    st.caption(f"Created: {alert['created_at']}")

                with col2:
                    if st.button("✅ Resolve", key=f"resolve_{alert['id']}"):
                        result = agents['monitor'].resolve_alert(alert['id'], 'dashboard_user')
                        if result['success']:
                            st.success("Resolved")
                            st.rerun()

                st.divider()
    else:
        st.info("No alerts to display")

    stats = agents['monitor'].get_alert_statistics()
    if stats:
        st.subheader("Alert Statistics")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Alerts", stats.get('total_alerts', 0))

        with col2:
            st.metric("Active Alerts", stats.get('active_alerts', 0))

        with col3:
            st.metric("Resolved Alerts", stats.get('resolved_alerts', 0))

with tab4:
    st.header("Reports")

    report_type = st.selectbox("Report Type", ["Summary Report", "Supplier Report"])

    if report_type == "Summary Report":
        if st.button("Generate Summary Report"):
            with st.spinner("Generating report..."):
                result = agents['comms'].generate_summary_report()
                if result['success']:
                    summary = result['summary']
                    st.json(summary)

                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("Risk Distribution")
                        risk_dist = summary.get('risk_distribution', {})
                        for level, count in risk_dist.items():
                            st.write(f"**{level}:** {count}")

                    with col2:
                        st.subheader("Alert Summary")
                        st.write(f"**Active Alerts:** {summary.get('active_alerts', 0)}")
                        severity_breakdown = summary.get('severity_breakdown', {})
                        for severity, count in severity_breakdown.items():
                            st.write(f"**{severity}:** {count}")
                else:
                    st.error(result.get('error'))

    elif report_type == "Supplier Report":
        supplier_names = {s['supplier_name']: s['id'] for s in suppliers}
        selected_supplier_name = st.selectbox("Select Supplier", list(supplier_names.keys()))

        if st.button("Generate Supplier Report"):
            supplier_id = supplier_names[selected_supplier_name]
            with st.spinner("Generating report..."):
                result = agents['comms'].generate_supplier_report(supplier_id)
                if result['success']:
                    st.json(result['report'])
                else:
                    st.error(result.get('error'))

with tab5:
    st.header("Administration")

    st.subheader("Data Import")

    uploaded_file = st.file_uploader("Upload Supplier Data (CSV)", type=['csv'])

    if uploaded_file is not None:
        if st.button("Import Data"):
            temp_path = f"/tmp/{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            result = agents['data'].ingest_csv(temp_path)
            os.remove(temp_path)

            if result['success']:
                st.success(result['message'])
            else:
                st.error(result.get('error'))

    st.subheader("Manual Override")

    supplier_names = {s['supplier_name']: s['id'] for s in suppliers}
    selected_supplier = st.selectbox("Select Supplier for Override", list(supplier_names.keys()))

    new_risk_level = st.selectbox("New Risk Level", ["Low", "Medium", "High"])
    reason = st.text_area("Reason for Override")
    reviewer = st.text_input("Reviewer Name")

    if st.button("Apply Override"):
        if not reason or not reviewer:
            st.error("Please provide reason and reviewer name")
        else:
            supplier_id = supplier_names[selected_supplier]
            result = agents['review'].override_risk_score(
                supplier_id,
                new_risk_level,
                reason,
                reviewer
            )

            if result['success']:
                st.success(result['message'])
            else:
                st.error(result.get('error'))

    st.subheader("Audit Trail")

    if st.button("View Recent Audit Logs"):
        audit_logs = agents['review'].get_audit_trail(limit=20)
        if audit_logs:
            for log in audit_logs:
                with st.expander(f"{log['action']} - {log['timestamp']}"):
                    st.json(log)
        else:
            st.info("No audit logs found")

st.sidebar.title("System Info")
st.sidebar.info(f"**Version:** 1.0.0")
st.sidebar.info(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")

if st.sidebar.button("🔄 Refresh Data"):
    st.cache_resource.clear()
    st.rerun()
