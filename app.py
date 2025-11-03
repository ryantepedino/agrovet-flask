# app.py
from flask import Flask, jsonify, Response
from flask_sqlalchemy import SQLAlchemy
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import io
import csv
import os

# =========================================
# 🔹 CONFIGURAÇÃO BÁSICA
# =========================================
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# =========================================
# 🔹 MODELO DO RELATÓRIO
# =========================================
class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fazenda = db.Column(db.String(120))
    mes_referencia = db.Column(db.String(50))
    veterinario = db.Column(db.String(120))
    observacoes = db.Column(db.Text)
    taxa_prenhez = db.Column(db.Float)
    taxa_concepcao = db.Column(db.Float)
    taxa_servico = db.Column(db.Float)
    partos_previstos = db.Column(db.Integer)
    inseminacoes = db.Column(db.Integer)
    diagnosticos_pos = db.Column(db.Integer)
    matrizes_expostas = db.Column(db.Integer)

# =========================================
# 🔹 ROTA DE SAÚDE
# =========================================
@app.route("/health")
def health():
    return jsonify({"status": "ok", "app": "Agrovet Premium Flask"})

# =========================================
# 🔹 ROTA PARA LISTAR RELATÓRIOS
# =========================================
@app.route("/api/reports")
def list_reports():
    reports = Report.query.all()
    return jsonify([
        {
            "id": r.id,
            "fazenda": r.fazenda,
            "mes_referencia": r.mes_referencia,
            "veterinario": r.veterinario,
            "taxa_prenhez": r.taxa_prenhez,
            "taxa_concepcao": r.taxa_concepcao,
            "taxa_servico": r.taxa_servico,
            "partos_previstos": r.partos_previstos,
        }
        for r in reports
    ])

# =========================================
# 🔹 ROTA PARA GERAR CSV
# =========================================
@app.route("/export/csv")
def export_csv():
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Fazenda", "Mês", "Veterinário", "Taxa Prenhez", "Taxa Concepção",
        "Taxa Serviço", "Partos Previstos", "Inseminações",
        "Diagnósticos Positivos", "Matrizes Expostas", "Observações"
    ])

    for r in Report.query.all():
        writer.writerow([
            r.fazenda, r.mes_referencia, r.veterinario,
            r.taxa_prenhez, r.taxa_concepcao, r.taxa_servico,
            r.partos_previstos, r.inseminacoes,
            r.diagnosticos_pos, r.matrizes_expostas,
            r.observacoes
        ])

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=relatorio_agrovet.csv"
    return response

# =========================================
# 🔹 ROTA PARA GERAR PDF
# =========================================
@app.route("/export/pdf")
def export_pdf():
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Cabeçalho Data Tech
    title = Paragraph("<b>Data Tech – Soluções Inteligentes</b><br/><br/><b>Relatório Agrovet Premium</b>", styles["Title"])
    story.append(title)
    story.append(Spacer(1, 20))

    # Dados em tabela
    data = [["Fazenda", "Mês", "Veterinário", "Prenhez", "Concepção", "Serviço"]]
    for r in Report.query.all():
        data.append([
            r.fazenda, r.mes_referencia, r.veterinario,
            f"{r.taxa_prenhez:.1f}%", f"{r.taxa_concepcao:.1f}%", f"{r.taxa_servico:.1f}%"
        ])

    table = Table(data, colWidths=[100, 70, 120, 60, 70, 70])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
    ]))
    story.append(table)

    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()

    response = Response(pdf, mimetype="application/pdf")
    response.headers["Content-Disposition"] = "attachment; filename=relatorio_agrovet.pdf"
    return response

# =========================================
# 🔹 ROTA PARA POPULAR O BANCO COM DADOS DE TESTE
# =========================================
@app.route("/seed")
def seed_data():
    db.drop_all()
    db.create_all()

    sample = Report(
        fazenda="Fazenda São João",
        mes_referencia="Out/2025",
        veterinario="Dr. Jean Tepedino",
        observacoes="Taxas dentro da média esperada. Rebanho saudável.",
        taxa_prenhez=82.5,
        taxa_concepcao=78.2,
        taxa_servico=89.7,
        partos_previstos=32,
        inseminacoes=45,
        diagnosticos_pos=28,
        matrizes_expostas=35
    )
    db.session.add(sample)
    db.session.commit()

    return jsonify({"message": "Banco populado com relatório de exemplo!"})

# =========================================
# 🔹 ROTA OCR (opcional, Google Cloud Vision)
# =========================================
@app.route("/api/ocr")
def ocr_placeholder():
    if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        return jsonify({"error": "OCR não configurado. Defina GOOGLE_APPLICATION_CREDENTIALS."}), 400
    return jsonify({"message": "OCR configurado e pronto!"})

# =========================================
# 🔹 MAIN
# =========================================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
