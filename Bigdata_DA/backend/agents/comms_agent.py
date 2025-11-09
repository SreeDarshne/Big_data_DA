import os
import sys
from typing import List, Dict, Any
from datetime import datetime
from io import BytesIO

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.supabase_client import get_client

class CommsAgent:
    def __init__(self):
        self.client = get_client()

    def generate_supplier_report(self, supplier_id: str) -> Dict[str, Any]:
        try:
            supplier_result = self.client.table('suppliers').select('*').eq('id', supplier_id).maybeSingle().execute()

            if not supplier_result.data:
                return {
                    'success': False,
                    'error': 'Supplier not found'
                }

            supplier = supplier_result.data

            scores_result = self.client.table('risk_scores')\
                .select('*')\
                .eq('supplier_id', supplier_id)\
                .order('prediction_date', desc=True)\
                .limit(5)\
                .execute()

            alerts_result = self.client.table('alerts')\
                .select('*')\
                .eq('supplier_id', supplier_id)\
                .eq('is_resolved', False)\
                .execute()

            report = {
                'supplier_info': supplier,
                'risk_scores': scores_result.data,
                'active_alerts': alerts_result.data,
                'generated_at': datetime.now().isoformat()
            }

            return {
                'success': True,
                'report': report
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def generate_pdf_report(self, supplier_id: str) -> bytes:
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

            report_data = self.generate_supplier_report(supplier_id)

            if not report_data['success']:
                return None

            supplier = report_data['report']['supplier_info']
            risk_scores = report_data['report']['risk_scores']
            alerts = report_data['report']['active_alerts']

            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=30
            )

            story.append(Paragraph(f"Supplier Risk Report", title_style))
            story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
            story.append(Spacer(1, 20))

            story.append(Paragraph(f"<b>Supplier Information</b>", styles['Heading2']))
            supplier_data = [
                ['Field', 'Value'],
                ['Name', supplier['supplier_name']],
                ['Code', supplier['supplier_code']],
                ['Country', supplier.get('country', 'N/A')],
                ['Industry', supplier.get('industry', 'N/A')],
                ['Status', supplier.get('status', 'N/A')]
            ]

            supplier_table = Table(supplier_data, colWidths=[150, 300])
            supplier_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(supplier_table)
            story.append(Spacer(1, 20))

            story.append(Paragraph(f"<b>Performance Metrics</b>", styles['Heading2']))
            metrics_data = [
                ['Metric', 'Score'],
                ['Financial Score', f"{supplier.get('financial_score', 0):.2f}"],
                ['Delivery Performance', f"{supplier.get('delivery_performance', 0):.2f}"],
                ['Compliance Score', f"{supplier.get('compliance_score', 0):.2f}"],
                ['ESG Score', f"{supplier.get('esg_score', 0):.2f}"],
                ['Market Reputation', f"{supplier.get('market_reputation', 0):.2f}"]
            ]

            metrics_table = Table(metrics_data, colWidths=[200, 100])
            metrics_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(metrics_table)
            story.append(Spacer(1, 20))

            if risk_scores:
                story.append(Paragraph(f"<b>Recent Risk Assessments</b>", styles['Heading2']))
                latest_score = risk_scores[0]
                story.append(Paragraph(f"Latest Risk Level: <b>{latest_score['risk_level']}</b>", styles['Normal']))
                story.append(Paragraph(f"Risk Score: {latest_score['risk_score']:.3f}", styles['Normal']))

            story.append(Spacer(1, 20))

            if alerts:
                story.append(Paragraph(f"<b>Active Alerts ({len(alerts)})</b>", styles['Heading2']))
                for alert in alerts[:5]:
                    story.append(Paragraph(f"• [{alert['severity']}] {alert['message']}", styles['Normal']))

            doc.build(story)

            pdf_bytes = buffer.getvalue()
            buffer.close()

            return pdf_bytes

        except ImportError:
            print("reportlab not installed, skipping PDF generation")
            return None
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return None

    def send_alert_email(self, alert_id: str, recipients: List[str]) -> Dict[str, Any]:
        try:
            alert_result = self.client.table('alerts')\
                .select('*, suppliers(supplier_name, supplier_code)')\
                .eq('id', alert_id)\
                .maybeSingle()\
                .execute()

            if not alert_result.data:
                return {
                    'success': False,
                    'error': 'Alert not found'
                }

            alert = alert_result.data

            email_content = f"""
            Alert Notification

            Supplier: {alert['suppliers']['supplier_name']} ({alert['suppliers']['supplier_code']})
            Alert Type: {alert['alert_type']}
            Severity: {alert['severity']}
            Message: {alert['message']}

            Created: {alert['created_at']}

            Please review and take appropriate action.
            """

            return {
                'success': True,
                'message': f'Email notification prepared for {len(recipients)} recipients',
                'email_content': email_content,
                'note': 'Email sending simulated (SMTP not configured)'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def generate_summary_report(self) -> Dict[str, Any]:
        try:
            suppliers = self.client.table('suppliers').select('*').eq('status', 'active').execute().data
            scores = self.client.table('risk_scores').select('*').execute().data
            alerts = self.client.table('alerts').select('*').eq('is_resolved', False).execute().data

            risk_distribution = {'Low': 0, 'Medium': 0, 'High': 0}
            for supplier in suppliers:
                supplier_scores = [s for s in scores if s['supplier_id'] == supplier['id']]
                if supplier_scores:
                    latest = max(supplier_scores, key=lambda x: x['prediction_date'])
                    risk_distribution[latest['risk_level']] += 1

            severity_counts = {}
            for alert in alerts:
                severity = alert['severity']
                severity_counts[severity] = severity_counts.get(severity, 0) + 1

            summary = {
                'total_suppliers': len(suppliers),
                'risk_distribution': risk_distribution,
                'active_alerts': len(alerts),
                'severity_breakdown': severity_counts,
                'generated_at': datetime.now().isoformat()
            }

            return {
                'success': True,
                'summary': summary
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
