from fastapi import APIRouter, HTTPException
from fastapi.responses import Response, StreamingResponse
import csv
from io import StringIO, BytesIO
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.data_agent import DataAgent
from agents.comms_agent import CommsAgent

router = APIRouter(prefix="/export", tags=["export"])

data_agent = DataAgent()
comms_agent = CommsAgent()

@router.get("/suppliers/csv")
async def export_suppliers_csv(status: str = None):
    try:
        filters = {}
        if status:
            filters['status'] = status

        suppliers = data_agent.fetch_suppliers(filters)

        if not suppliers:
            raise HTTPException(status_code=404, detail="No suppliers found")

        output = StringIO()
        if suppliers:
            fieldnames = suppliers[0].keys()
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(suppliers)

        csv_data = output.getvalue()
        output.close()

        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=suppliers_{status or 'all'}.csv"
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/supplier/{supplier_id}/pdf")
async def export_supplier_pdf(supplier_id: str):
    try:
        pdf_bytes = comms_agent.generate_pdf_report(supplier_id)

        if pdf_bytes is None:
            raise HTTPException(
                status_code=500,
                detail="PDF generation failed. Ensure reportlab is installed."
            )

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=supplier_report_{supplier_id}.pdf"
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts/csv")
async def export_alerts_csv(is_resolved: bool = False):
    try:
        from agents.monitor_agent import MonitorAgent
        monitor_agent = MonitorAgent()

        if is_resolved:
            alerts = monitor_agent.client.table('alerts').select('*').eq('is_resolved', True).execute().data
        else:
            alerts = monitor_agent.get_active_alerts()

        if not alerts:
            raise HTTPException(status_code=404, detail="No alerts found")

        output = StringIO()
        fieldnames = ['id', 'supplier_id', 'alert_type', 'severity', 'message', 'is_resolved', 'created_at']
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()

        for alert in alerts:
            writer.writerow({k: alert.get(k) for k in fieldnames})

        csv_data = output.getvalue()
        output.close()

        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=alerts_{'resolved' if is_resolved else 'active'}.csv"
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/risk-scores/csv")
async def export_risk_scores_csv():
    try:
        from agents.score_agent import ScoreAgent
        score_agent = ScoreAgent()

        risk_scores = score_agent.client.table('risk_scores')\
            .select('*, suppliers(supplier_name, supplier_code)')\
            .order('prediction_date', desc=True)\
            .execute().data

        if not risk_scores:
            raise HTTPException(status_code=404, detail="No risk scores found")

        output = StringIO()
        writer = csv.writer(output)

        writer.writerow([
            'Supplier Name',
            'Supplier Code',
            'Risk Level',
            'Risk Score',
            'Prediction Date',
            'Model Version'
        ])

        for score in risk_scores:
            supplier_data = score.get('suppliers', {})
            writer.writerow([
                supplier_data.get('supplier_name', 'N/A'),
                supplier_data.get('supplier_code', 'N/A'),
                score.get('risk_level'),
                score.get('risk_score'),
                score.get('prediction_date'),
                score.get('model_version')
            ])

        csv_data = output.getvalue()
        output.close()

        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=risk_scores.csv"
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/pdf")
async def export_summary_pdf():
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from datetime import datetime

        summary_result = comms_agent.generate_summary_report()

        if not summary_result['success']:
            raise HTTPException(status_code=400, detail=summary_result.get('error'))

        summary = summary_result['summary']

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        story.append(Paragraph("Supplier Risk Summary Report", styles['Title']))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
        story.append(Spacer(1, 20))

        story.append(Paragraph("Overview", styles['Heading2']))
        story.append(Paragraph(f"Total Suppliers: {summary.get('total_suppliers', 0)}", styles['Normal']))
        story.append(Paragraph(f"Active Alerts: {summary.get('active_alerts', 0)}", styles['Normal']))
        story.append(Spacer(1, 20))

        story.append(Paragraph("Risk Distribution", styles['Heading2']))
        risk_data = [['Risk Level', 'Count']]
        for level, count in summary.get('risk_distribution', {}).items():
            risk_data.append([level, str(count)])

        risk_table = Table(risk_data)
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        story.append(risk_table)

        doc.build(story)

        pdf_bytes = buffer.getvalue()
        buffer.close()

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=summary_report.pdf"
            }
        )

    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="reportlab not installed. Install with: pip install reportlab"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
