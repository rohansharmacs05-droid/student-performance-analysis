import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_student_pdf_report(
    student_name="Student",
    usn="N/A",
    g1=10,
    g2=10,
    study_hours=5.0,
    absences=0,
    failures=0,
    predicted_grade=12.5,
    model_name="Random Forest",
    topic_studied="Mathematics & Science",
    time_spent_hours=3.0,
    quiz_score=8,
    total_quiz_questions=10,
    weak_topics=None,
    personalized_suggestions=None
):
    if weak_topics is None:
        weak_topics = []
    if personalized_suggestions is None:
        personalized_suggestions = []

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=32,
        bottomMargin=32
    )

    styles = getSampleStyleSheet()

    # Custom styles
    college_title_style = ParagraphStyle(
        "CollegeTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#1A365D"),
        alignment=1
    )

    college_sub_style = ParagraphStyle(
        "CollegeSub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#4A5568"),
        alignment=1
    )

    report_title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#4778BD"),
        alignment=1
    )

    section_header_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=4
    )

    normal_style = ParagraphStyle(
        "NormalText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#2D3748")
    )

    bold_style = ParagraphStyle(
        "BoldText",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1A202C")
    )

    tip_style = ParagraphStyle(
        "TipText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12.5,
        textColor=colors.HexColor("#2D3748")
    )

    elements = []

    # 1. Header Box
    elements.append(Paragraph("VIDYAVARDHAKA COLLEGE OF ENGINEERING", college_title_style))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("Autonomous Institute, Affiliated to Visvesvaraya Technological University (VTU), Belagavi", college_sub_style))
    elements.append(Paragraph("Approved by AICTE, New Delhi & Govt. of Karnataka | Accredited by NBA & NAAC with 'A' Grade", college_sub_style))
    elements.append(Paragraph("Gokulam III Stage, Mysuru - 570 002, Karnataka, India", college_sub_style))
    elements.append(Spacer(1, 8))

    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#4778BD"), spaceAfter=6))
    elements.append(Paragraph("STUDENT ACADEMIC PERFORMANCE & UNDERSTANDING REPORT", report_title_style))
    elements.append(Paragraph("Mini-Project: Student Performance Prediction Using Machine Learning | Guide: Prof. Rashmi K", college_sub_style))
    elements.append(Spacer(1, 10))

    # 2. Student Info Table
    now_str = datetime.now().strftime("%B %d, %Y - %I:%M %p")
    student_data = [
        [
            Paragraph("<b>Student Name:</b>", normal_style),
            Paragraph(student_name if student_name else "Student", bold_style),
            Paragraph("<b>USN / Roll No:</b>", normal_style),
            Paragraph(usn if usn else "N/A", bold_style)
        ],
        [
            Paragraph("<b>Report Date:</b>", normal_style),
            Paragraph(now_str, normal_style),
            Paragraph("<b>Project SDG:</b>", normal_style),
            Paragraph("SDG 4 - Quality Education", normal_style)
        ]
    ]
    t_student = Table(student_data, colWidths=[90, 180, 95, 175])
    t_student.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_student)
    elements.append(Spacer(1, 12))

    # 3. Machine Learning Grade Prediction Section
    elements.append(Paragraph("1. Machine Learning Grade Prediction Analysis", section_header_style))

    standing = "Distinction Standing (>= 15/20)" if predicted_grade >= 15 else ("Good Academic Progress (10-14.9/20)" if predicted_grade >= 10 else "Needs Targeted Support (< 10/20)")
    standing_color = colors.HexColor("#10B981") if predicted_grade >= 15 else (colors.HexColor("#3B82F6") if predicted_grade >= 10 else colors.HexColor("#F59E0B"))

    pred_table_data = [
        [
            Paragraph("<b>Input Academic Indicators</b>", bold_style),
            Paragraph("<b>ML Prediction Outcomes</b>", bold_style)
        ],
        [
            Paragraph(
                f"• First Period Grade (G1): <b>{g1} / 20</b><br/>"
                f"• Second Period Grade (G2): <b>{g2} / 20</b><br/>"
                f"• Weekly Study Hours: <b>{study_hours:.1f} hrs/week</b><br/>"
                f"• Recorded Absences: <b>{absences} sessions</b><br/>"
                f"• Past Class Failures: <b>{failures}</b>",
                normal_style
            ),
            Paragraph(
                f"• Model Algorithm: <b>{model_name} Regressor</b><br/>"
                f"• <b>Estimated Final Grade (G3): <font size=11 color='#1E3A8A'>{predicted_grade:.2f} / 20</font></b><br/>"
                f"• Reference Target Benchmark: <b>15.00 / 20</b><br/>"
                f"• Performance Standing: <b>{standing}</b><br/>"
                f"• Calculated Percentage: <b>{(predicted_grade/20)*100:.1f}%</b>",
                normal_style
            )
        ]
    ]
    t_pred = Table(pred_table_data, colWidths=[270, 270])
    t_pred.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#EFF6FF")),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#FFFFFF")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#93C5FD")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#DBEAFE")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(t_pred)
    elements.append(Spacer(1, 12))

    # 4. Topic Understanding Quiz Assessment
    elements.append(Paragraph("2. Topic-Based Understanding Quiz Assessment", section_header_style))

    quiz_pct = (quiz_score / total_quiz_questions) * 100 if total_quiz_questions > 0 else 0
    understanding_level = "High Understanding" if quiz_score >= 8 else ("Moderate Understanding" if quiz_score >= 5 else "Needs Revision")

    weak_text = ", ".join(weak_topics) if weak_topics else "None (All questions answered correctly!)"

    quiz_table_data = [
        [
            Paragraph("<b>Topic Studied:</b>", normal_style),
            Paragraph(f"<b>{topic_studied}</b>", normal_style),
            Paragraph("<b>Time Spent Studying:</b>", normal_style),
            Paragraph(f"<b>{time_spent_hours:.1f} hours</b>", normal_style)
        ],
        [
            Paragraph("<b>Quiz Score:</b>", normal_style),
            Paragraph(f"<b>{quiz_score} / {total_quiz_questions} ({quiz_pct:.0f}%)</b>", bold_style),
            Paragraph("<b>Understanding Level:</b>", normal_style),
            Paragraph(f"<b>{understanding_level}</b>", normal_style)
        ],
        [
            Paragraph("<b>Identified Weak Topics:</b>", normal_style),
            Paragraph(f"<font color='#B91C1C'><b>{weak_text}</b></font>", normal_style),
            Paragraph("<b>Assessment Type:</b>", normal_style),
            Paragraph("Formative Concept Check", normal_style)
        ]
    ]
    t_quiz = Table(quiz_table_data, colWidths=[120, 160, 120, 140])
    t_quiz.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#FDFCFB")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#FDE68A")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#FEF3C7")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    elements.append(t_quiz)
    elements.append(Spacer(1, 12))

    # 5. Personalized Study Suggestions & Action Plan
    elements.append(Paragraph("3. Personalized Study Suggestions & Academic Action Plan", section_header_style))

    if not personalized_suggestions:
        personalized_suggestions = [
            f"Allocate at least {max(6.0, study_hours + 1.5):.1f} dedicated hours per week focusing on conceptual fundamentals.",
            "Review previous period exam mistakes and clarify recurring questions with instructors.",
            "Complete at least 15 practice questions weekly for each topic identified as weak.",
            "Maintain consistent daily attendance to avoid missed lecture topics and practical sessions."
        ]

    suggestion_rows = []
    for idx, sug in enumerate(personalized_suggestions, start=1):
        suggestion_rows.append([
            Paragraph(f"<b>{idx}.</b>", bold_style),
            Paragraph(sug, tip_style)
        ])

    t_sug = Table(suggestion_rows, colWidths=[24, 516])
    t_sug.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#F1F5F9")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_sug)
    elements.append(Spacer(1, 16))

    # 6. Team & Endorsement Signatures
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=10))

    team_data = [
        [
            Paragraph("<b>Project Team Members:</b><br/>• PrithviSingh L Rathod (4VV24CI129)<br/>• PruthviRaj G (4VV24CI131)<br/>• Rohan Sharma C S (4VV24CI142)", college_sub_style),
            Paragraph("<b>Student Signature</b><br/><br/>_______________________", normal_style),
            Paragraph("<b>Project Guide Signature</b><br/><b>Prof. Rashmi K</b><br/>_______________________", normal_style)
        ]
    ]
    t_team = Table(team_data, colWidths=[240, 150, 150])
    t_team.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))
    elements.append(t_team)

    doc.build(elements)
    buf.seek(0)
    return buf.getvalue()
