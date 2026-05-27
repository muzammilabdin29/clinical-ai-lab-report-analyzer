import os, io, json, tempfile
from PyPDF2 import PdfReader
from PIL import Image, ImageEnhance
import pypdfium2, pytesseract
from pydantic import BaseModel

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from groq import Groq
from dotenv import load_dotenv
import uvicorn

# PDF Generation imports
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt
from datetime import datetime

load_dotenv()

# --------------------
# 🔑 Load Groq API Key
# --------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("❌ Please set GROQ_API_KEY in your environment or .env")

groq_client = Groq(api_key=GROQ_API_KEY)

# --------------------
# ⚙️ FastAPI Setup
# --------------------
app = FastAPI(title="Lab Report Summarizer (AI)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

pytesseract.pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"


# ----------------------------------------------------
# 📝 Extract Text from PDF
# ----------------------------------------------------
def extract_text(pdf_stream: io.BytesIO) -> str:
    try:
        reader = PdfReader(pdf_stream)
        text = "".join(page.extract_text() or "" for page in reader.pages)
        if text.strip():
            return text
    except Exception as e:
        print(f"⚠️ PyPDF2 extraction failed: {e}")

    try:
        pdf_stream.seek(0)
        text = ""
        pdf = pypdfium2.PdfDocument(pdf_stream)

        for page in pdf:
            img = page.render(scale=2).to_pil().convert("L")
            img = ImageEnhance.Contrast(img).enhance(2)
            text += pytesseract.image_to_string(img)

        return text.strip()
    except Exception as e:
        print(f"⚠️ OCR extraction failed (Is Tesseract-OCR installed?): {e}")
        return ""


# ----------------------------------------------------
# 🤖 Groq Chat Helper
# ----------------------------------------------------
def groq_chat(system, user):
    resp = groq_client.chat.completions.create( 
        model="llama-3.3-70b-versatile", 
        messages=[ 
            {"role": "system", "content": system}, 
            {"role": "user", "content": user} 
        ], 
        temperature=0.2, 
    ) 
    return resp.choices[0].message.content


# ----------------------------------------------------
# 📊 Generate Charts for Lab Data
# ----------------------------------------------------
def generate_charts(lab_data):
    """Generate visual charts from lab data and return image paths"""
    chart_paths = []
    
    if not lab_data:
        return chart_paths
    
    # Chart 1: Status Overview (Pie Chart)
    status_counts = {"normal": 0, "high": 0, "low": 0}
    for item in lab_data:
        status = item.get("status", "normal")
        status_counts[status] = status_counts.get(status, 0) + 1
    
    fig, ax = plt.subplots(figsize=(6, 4))
    colors_map = {"normal": "#4CAF50", "high": "#FF5252", "low": "#FFC107"}
    labels = [f"{k.title()}: {v}" for k, v in status_counts.items() if v > 0]
    sizes = [v for v in status_counts.values() if v > 0]
    chart_colors = [colors_map[k] for k in status_counts.keys() if status_counts[k] > 0]
    
    ax.pie(sizes, labels=labels, colors=chart_colors, autopct='%1.1f%%', startangle=90)
    ax.set_title('Test Results Overview', fontsize=14, fontweight='bold')
    
    temp_dir = tempfile.gettempdir()
    pie_path = os.path.join(temp_dir, "status_pie.png")
    plt.tight_layout()
    plt.savefig(pie_path, dpi=150, bbox_inches='tight')
    plt.close()
    chart_paths.append(pie_path)
    
    # Chart 2: Abnormal Values Bar Chart
    abnormal_tests = [item for item in lab_data if item.get("status") != "normal"]
    
    if abnormal_tests:
        fig, ax = plt.subplots(figsize=(8, 5))
        test_names = [item["test"][:20] for item in abnormal_tests]  # Truncate long names
        values = [float(item["value"]) for item in abnormal_tests]
        bar_colors = [colors_map[item["status"]] for item in abnormal_tests]
        
        bars = ax.barh(test_names, values, color=bar_colors)
        ax.set_xlabel('Value', fontsize=10)
        ax.set_title('Abnormal Test Values', fontsize=14, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        
        bar_path = os.path.join(temp_dir, "abnormal_bar.png")
        plt.tight_layout()
        plt.savefig(bar_path, dpi=150, bbox_inches='tight')
        plt.close()
        chart_paths.append(bar_path)
    
    return chart_paths


# ----------------------------------------------------
# 📄 Generate Beautiful PDF Report
# ----------------------------------------------------
def generate_pdf_report(summary, lab_data, chart_paths):
    """Generate a professional PDF report with summary and visualizations"""
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#0D47A1'),
        spaceAfter=10,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        alignment=TA_JUSTIFY,
        spaceAfter=8,
        leading=16
    )
    
    # Header
    story.append(Paragraph("📋 Lab Report Analysis", title_style))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", 
                          ParagraphStyle('DateStyle', parent=styles['Normal'], fontSize=10, 
                                       textColor=colors.grey, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.3*inch))
    
    # Summary Section
    story.append(Paragraph("📝 Your Report Summary", heading_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Create a more compact bullet style
    bullet_style = ParagraphStyle(
        'BulletStyle',
        parent=styles['BodyText'],
        fontSize=10,
        leftIndent=20,
        spaceAfter=6,
        leading=14
    )
    
    section_style = ParagraphStyle(
        'SectionStyle',
        parent=styles['Heading3'],
        fontSize=13,
        textColor=colors.HexColor('#0277BD'),
        spaceAfter=8,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    )
    
    # Parse and format the summary
    summary_lines = summary.split('\n')
    for line in summary_lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if it's a heading (starts with ** and contains emoji)
        if line.startswith('**') and any(emoji in line for emoji in ['📊', '⚠️', '✅', '💡']):
            # Remove ** and format as section heading
            clean_line = line.replace('**', '')
            story.append(Paragraph(clean_line, section_style))
        elif line.startswith('•'):
            # Bullet point
            clean_line = line.replace('•', '●')  # Use a better bullet
            story.append(Paragraph(clean_line, bullet_style))
        elif line.startswith('**'):
            # Bold text (section heading without emoji)
            clean_line = f"<b>{line.replace('**', '')}</b>"
            story.append(Paragraph(clean_line, body_style))
        else:
            # Regular paragraph
            story.append(Paragraph(line, body_style))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Add Charts
    if chart_paths:
        story.append(Paragraph("📊 Visual Insights", heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        for chart_path in chart_paths:
            try:
                img = RLImage(chart_path, width=5*inch, height=3.5*inch)
                story.append(img)
                story.append(Spacer(1, 0.2*inch))
            except:
                pass
    
    # Lab Data Table
    if lab_data:
        story.append(PageBreak())
        story.append(Paragraph("🔬 Detailed Test Results", heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Create table data
        table_data = [['Test Name', 'Value', 'Normal Range', 'Status']]
        
        for item in lab_data:
            status = item.get('status', 'normal')
            status_emoji = '✅' if status == 'normal' else ('⚠️' if status == 'low' else '🔴')
            
            table_data.append([
                item.get('test', 'N/A'),
                str(item.get('value', 'N/A')),
                f"{item.get('normal_low', 'N/A')} - {item.get('normal_high', 'N/A')}",
                f"{status_emoji} {status.title()}"
            ])
        
        # Create table
        table = Table(table_data, colWidths=[2.5*inch, 1*inch, 1.5*inch, 1.2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        story.append(table)
    
    # Footer
    story.append(Spacer(1, 0.4*inch))
    footer_style = ParagraphStyle('Footer', parent=styles['Normal'], 
                                  fontSize=9, textColor=colors.grey, alignment=TA_CENTER)
    story.append(Paragraph("⚕️ This report is for informational purposes only. Please consult with your healthcare provider.", footer_style))
    story.append(Paragraph("🔒 Keep this report confidential and secure.", footer_style))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    return buffer


# ----------------------------------------------------
# 🌐 Serve Frontend Webpage directly at root URL
# ----------------------------------------------------
@app.get("/")
async def serve_index():
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    index_path = os.path.join(parent_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Clinical AI Backend is running! Please place index.html in the root folder."}


# ----------------------------------------------------
# ✅ Lab Report Summary + Abnormality Detection
# ----------------------------------------------------
@app.post("/generate_report/")
async def generate_report(file: UploadFile = File(...)):
    pdf_bytes = await file.read()
    text = extract_text(io.BytesIO(pdf_bytes))[:2000]

    summary = groq_chat(
    "You are an expert medical explainer who writes short, simple summaries for non-medical users. \
    Avoid medical jargon, avoid medicines, and never scare the user. Always be friendly, clear, and reassuring.",
    f"""
    Analyze this lab report and produce a clean, structured summary.

    FORMAT THE OUTPUT EXACTLY LIKE THIS (use ** for bold, • for bullets):

    **📊 Overall Health Status**
    2–3 short sentences describing the user's general health condition in clear, simple language.

    **⚠️ Areas That Need Attention**
    • Test Name (Value): Simple one-line explanation of what it means  
    • Test Name (Value): Simple one-line explanation  
    (Only include HIGH or LOW values)

    **✅ Good News**
    • Mention 2–3 normal test categories  
    • Keep it positive and reassuring  

    **💡 Recommended Actions**
    • Diet: Foods to add or avoid (only natural foods, no medicines)  
    • Lifestyle: Exercise, water intake, sleep, stress  
    • Other: Simple habits (sunlight, physical activity, posture)  
    (Do NOT suggest supplements, pills, or medical treatments)

    RULES:
    - Use extremely simple language a 12-year-old can understand  
    - ONE line per bullet point  
    - NEVER mention diseases unless extremely common  
    - NEVER give medical advice or prescribe medicine  
    - Keep tone friendly, positive, and supportive  

    Lab Report Text:
    {text}
    """
    )


    extraction_prompt = f"""
    Extract all lab test results from the report.
    Respond ONLY in this JSON format (NO text):

    [
      {{
        "test": "Hemoglobin",
        "value": 9.5,
        "normal_low": 12,
        "normal_high": 16
      }}
    ]

    Skip non-numeric values.
    Report Text:
    {text}
    """

    raw_json = groq_chat("Return JSON only.", extraction_prompt)

    try:
        lab_data = json.loads(raw_json)
    except:
        lab_data = []

    for item in lab_data:
        value = float(item["value"])
        low = float(item["normal_low"])
        high = float(item["normal_high"])

        if value < low:
            item["status"] = "low"
        elif value > high:
            item["status"] = "high"
        else:
            item["status"] = "normal"

    return {
        "status": "success",
        "summary": summary,
        "chart_data": lab_data
    }


# ----------------------------------------------------
# 📥 NEW — Download PDF Report
# ----------------------------------------------------
@app.post("/download_report/")
async def download_report(data: dict):
    """Generate and download a PDF report with summary and visualizations"""
    
    summary = data.get("summary", "")
    lab_data = data.get("chart_data", [])
    
    # Generate charts
    chart_paths = generate_charts(lab_data)
    
    # Generate PDF
    pdf_buffer = generate_pdf_report(summary, lab_data, chart_paths)
    
    # Clean up temporary chart files
    for path in chart_paths:
        try:
            os.remove(path)
        except:
            pass
    
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=lab_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        }
    )


class ChatRequest(BaseModel):
    message: str
    summary: str = ""
    chart_data: list = []


@app.post("/chat/")
async def chat_about_report(data: ChatRequest):
    context = f"Here is the medical report summary:\n{data.summary}\n\n"

    if data.chart_data:
        context += "Here are the lab results detected:\n"
        for item in data.chart_data:
            context += f"- {item['test']}: {item['value']} (Normal: {item['normal_low']}–{item['normal_high']}) Status: {item['status']}\n"

    response = groq_chat(
        "You are a friendly medical assistant. Explain clearly in calm, simple language. Do NOT prescribe medications.",
        f"{context}\n\nUser question: {data.message}"
    )

    return {"reply": response}


# ----------------------------------------------------
# 🧠 General ChatGPT Style Chatbot
# ----------------------------------------------------
class GeneralChatRequest(BaseModel):
    message: str
    summary: str = ""
    chart_data: list = []

@app.post("/chat_general/")
async def chat_general(data: GeneralChatRequest):
    context = ""

    if data.summary:
        context += f"Medical Report Summary:\n{data.summary}\n\n"

    if data.chart_data:
        context += "Lab Results:\n"
        for item in data.chart_data:
            context += f"- {item['test']}: {item['value']} (Normal: {item['normal_low']}–{item['normal_high']}) Status: {item['status']}\n"
        context += "\n"

    response = groq_chat(
        "You are a friendly conversational AI. Explain clearly in simple language. Do not prescribe medicine.",
        context + "User Question: " + data.message
    )

    return {"reply": response}


# ----------------------------------------------------
# 🚀 Run Server
# ----------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8080, reload=True)