import os
from datetime import datetime

# Optional imports with fallbacks
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

def generate_pdf_report(user, plans, tasks, interviews, readiness_score, filepath):
    """
    Generates a professional PDF progress report.
    """
    if not REPORTLAB_AVAILABLE:
        # Graceful fallback: Write text report
        with open(filepath, 'w') as f:
            f.write(f"INTERVIEWPREP PRO - PROGRESS REPORT\n")
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            f.write(f"User: {user.username} ({user.email})\n")
            f.write(f"Target: {user.company_name} on {user.interview_date}\n")
            f.write(f"Readiness Score: {readiness_score}%\n\n")
            f.write("Note: ReportLab is not installed, falling back to text format.\n")
        return True

    # 1. Initialize Document
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # 2. Custom Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#4f46e5'),
        alignment=1, # Center
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        leading=12,
        textColor=colors.HexColor('#64748b'),
        alignment=1,
        spaceAfter=30
    )
    
    h1_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155')
    )
    
    bold_body_style = ParagraphStyle(
        'BoldBodyTextCustom',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    # 3. Header
    story.append(Paragraph("InterviewPrep Pro", title_style))
    story.append(Paragraph(f"Personalized 30-Day Preparation Tracker Progress Report &bull; Generated {datetime.now().strftime('%d %b, %Y')}", subtitle_style))
    
    # 4. Profile Summary
    story.append(Paragraph("Candidate & Target Profile", h1_style))
    profile_data = [
        [Paragraph("<b>Username:</b>", body_style), Paragraph(user.username, body_style),
         Paragraph("<b>Target Company:</b>", body_style), Paragraph(user.company_name, body_style)],
        [Paragraph("<b>Email:</b>", body_style), Paragraph(user.email, body_style),
         Paragraph("<b>Interview Date:</b>", body_style), Paragraph(user.interview_date.strftime('%d %b, %Y') if user.interview_date else 'N/A', body_style)],
        [Paragraph("<b>Experience Level:</b>", body_style), Paragraph(user.experience_level, body_style),
         Paragraph("<b>Skill Level:</b>", body_style), Paragraph(user.skill_level, body_style)],
        [Paragraph("<b>Daily Study Hours:</b>", body_style), Paragraph(f"{user.daily_hours} hrs/day", body_style),
         Paragraph("<b>Current Readiness:</b>", bold_body_style), Paragraph(f"<b>{readiness_score}%</b>", bold_body_style)]
    ]
    
    profile_table = Table(profile_data, colWidths=[110, 150, 110, 150])
    profile_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    story.append(profile_table)
    story.append(Spacer(1, 20))
    
    # 5. Study Plan Metrics
    story.append(Paragraph("30-Day Study Schedule Summary", h1_style))
    
    completed_days = sum(1 for p in plans if p.is_completed)
    total_days = len(plans)
    
    w1_done = sum(1 for p in plans if p.week_number == 1 and p.is_completed)
    w2_done = sum(1 for p in plans if p.week_number == 2 and p.is_completed)
    w3_done = sum(1 for p in plans if p.week_number == 3 and p.is_completed)
    w4_done = sum(1 for p in plans if p.week_number == 4 and p.is_completed)
    
    metrics_data = [
        [Paragraph("<b>Metric</b>", bold_body_style), Paragraph("<b>Progress Details</b>", bold_body_style), Paragraph("<b>Completion Rate</b>", bold_body_style)],
        [Paragraph("Week 1: Python Fundamentals", body_style), Paragraph(f"{w1_done} of 7 Days Completed", body_style), Paragraph(f"{round(w1_done/7*100)}%", body_style)],
        [Paragraph("Week 2: Advanced Python & DB", body_style), Paragraph(f"{w2_done} of 8 Days Completed", body_style), Paragraph(f"{round(w2_done/8*100)}%", body_style)],
        [Paragraph("Week 3: Full Stack Development", body_style), Paragraph(f"{w3_done} of 8 Days Completed", body_style), Paragraph(f"{round(w3_done/8*100)}%", body_style)],
        [Paragraph("Week 4: Interview Prep", body_style), Paragraph(f"{w4_done} of 7 Days Completed", body_style), Paragraph(f"{round(w4_done/7*100)}%", body_style)],
        [Paragraph("<b>Overall Study Schedule</b>", bold_body_style), Paragraph(f"<b>{completed_days} of {total_days} Days Completed</b>", bold_body_style), Paragraph(f"<b>{round(completed_days/total_days*100) if total_days > 0 else 0}%</b>", bold_body_style)]
    ]
    
    metrics_table = Table(metrics_data, colWidths=[200, 180, 140])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#f1f5f9')),
    ]))
    story.append(metrics_table)
    story.append(Spacer(1, 20))
    
    # Page Break for clean formatting
    story.append(PageBreak())
    
    # 6. Tasks Checklist Summary
    story.append(Paragraph("Task Checklist Summary", h1_style))
    completed_tasks = sum(1 for t in tasks if t.is_completed)
    total_tasks = len(tasks)
    
    tasks_text = f"Candidate has added <b>{total_tasks} custom prep tasks</b>, with <b>{completed_tasks} completed</b> and <b>{total_tasks - completed_tasks} pending</b>."
    story.append(Paragraph(tasks_text, body_style))
    story.append(Spacer(1, 10))
    
    if tasks:
        # Show top 8 tasks
        task_rows = [[Paragraph("<b>Task Title</b>", bold_body_style), Paragraph("<b>Priority</b>", bold_body_style), Paragraph("<b>Status</b>", bold_body_style)]]
        for t in tasks[:10]:
            status_text = "<font color='green'>Completed</font>" if t.is_completed else "<font color='orange'>Pending</font>"
            task_rows.append([
                Paragraph(t.title, body_style),
                Paragraph(t.priority, body_style),
                Paragraph(status_text, body_style)
            ])
            
        task_table = Table(task_rows, colWidths=[320, 100, 100])
        task_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ]))
        story.append(task_table)
        if len(tasks) > 10:
            story.append(Paragraph(f"<i>And {len(tasks) - 10} more tasks...</i>", subtitle_style))
    else:
        story.append(Paragraph("No custom checklist tasks registered.", body_style))
    
    story.append(Spacer(1, 25))
    
    # 7. Mock Interview Results
    story.append(Paragraph("Mock Interview Performance", h1_style))
    if interviews:
        interview_rows = [[Paragraph("<b>Category</b>", bold_body_style), Paragraph("<b>Score</b>", bold_body_style), Paragraph("<b>Percentage</b>", bold_body_style), Paragraph("<b>Date Taken</b>", bold_body_style)]]
        for idx, item in enumerate(interviews[:5]):
            pct = round(item.score / item.total_questions * 100)
            pct_color = "green" if pct >= 80 else ("orange" if pct >= 50 else "red")
            pct_text = f"<font color='{pct_color}'><b>{pct}%</b></font>"
            
            interview_rows.append([
                Paragraph(item.category, body_style),
                Paragraph(f"{item.score} / {item.total_questions}", body_style),
                Paragraph(pct_text, body_style),
                Paragraph(item.date_taken.strftime('%d %b, %Y'), body_style)
            ])
            
        interview_table = Table(interview_rows, colWidths=[180, 100, 100, 140])
        interview_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ]))
        story.append(interview_table)
    else:
        story.append(Paragraph("No mock interviews simulated yet.", body_style))
        
    story.append(Spacer(1, 30))
    story.append(Paragraph("<b>End of Report. Keep up the dedication to unlock your full stack potential!</b>", body_style))
    
    # 8. Build Document
    doc.build(story)
    return True


def generate_excel_report(plans, tasks, interviews, filepath):
    """
    Generates a detailed multi-sheet Excel study progress file.
    """
    if not OPENPYXL_AVAILABLE:
        # Fallback: write a basic CSV
        import csv
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Study Plans Overview"])
            writer.writerow(["Day", "Topic", "Hours", "Completed"])
            for p in plans:
                writer.writerow([p.day_number, p.topic, p.hours_allocated, "Yes" if p.is_completed else "No"])
        return True

    # 1. Create workbook
    wb = Workbook()
    
    # 2. Sheet 1: Study Schedule
    ws1 = wb.active
    ws1.title = "Study Schedule"
    
    # Styles
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='4F46E5', end_color='4F46E5', fill_type='solid')
    bold_font = Font(name='Arial', size=10, bold=True)
    regular_font = Font(name='Arial', size=10)
    center_align = Alignment(horizontal='center')
    left_align = Alignment(horizontal='left')
    
    # Add titles
    ws1.append(["Day Number", "Week", "Study Topic", "Hours Allocated", "Status"])
    for cell in ws1[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        
    for p in plans:
        status_text = "Completed" if p.is_completed else "Pending"
        ws1.append([p.day_number, p.week_number, p.topic, p.hours_allocated, status_text])
        
    # Auto-adjust columns widths
    for col in ws1.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = col[0].column_letter
        ws1.column_dimensions[col_letter].width = max(max_len + 3, 10)
        
    # 3. Sheet 2: Tasks Checklist
    ws2 = wb.create_sheet(title="Tasks Checklist")
    ws2.append(["Task Title", "Priority", "Deadline", "Status", "Date Created"])
    for cell in ws2[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        
    for t in tasks:
        status_text = "Completed" if t.is_completed else "Pending"
        deadline_text = t.deadline.strftime('%Y-%m-%d') if t.deadline else 'No deadline'
        created_text = t.created_at.strftime('%Y-%m-%d')
        ws2.append([t.title, t.priority, deadline_text, status_text, created_text])
        
    for col in ws2.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = col[0].column_letter
        ws2.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
    # 4. Sheet 3: Mock Interviews
    ws3 = wb.create_sheet(title="Mock Interviews")
    ws3.append(["Interview Category", "Score Obtained", "Total Questions", "Percentage", "Date Taken"])
    for cell in ws3[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        
    for item in interviews:
        pct = round(item.score / item.total_questions * 100) if item.total_questions > 0 else 0
        date_text = item.date_taken.strftime('%Y-%m-%d %H:%M')
        ws3.append([item.category, item.score, item.total_questions, f"{pct}%", date_text])
        
    for col in ws3.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = col[0].column_letter
        ws3.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
    # Save Workbook
    wb.save(filepath)
    return True


def generate_completion_certificate(user, date_str, filepath):
    """
    Generates a professional PDF certificate of completion.
    """
    if not REPORTLAB_AVAILABLE:
        # Fallback to plain text
        with open(filepath, 'w') as f:
            f.write(f"====================================================\n")
            f.write(f"             CERTIFICATE OF COMPLETION\n")
            f.write(f"====================================================\n\n")
            f.write(f"This is to certify that\n\n")
            f.write(f"               {user.username}\n\n")
            f.write(f"has successfully completed the 30-Day Python Full Stack\n")
            f.write(f"Developer Preparation Track at InterviewPrep Pro.\n\n")
            f.write(f"Completion Date: {date_str}\n")
            f.write(f"InterviewPrep Pro Certification Committee\n")
        return True

    from reportlab.lib.pagesizes import landscape, letter
    
    # Landscape Letter: 792 x 612 pt
    doc = SimpleDocTemplate(
        filepath,
        pagesize=landscape(letter),
        rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # Custom certificate styles
    cert_title_style = ParagraphStyle(
        'CertTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=32,
        leading=38,
        textColor=colors.HexColor('#1e1b4b'), # Deep Indigo
        alignment=1, # Center
        spaceAfter=15
    )
    
    cert_subtitle_style = ParagraphStyle(
        'CertSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#64748b'), # Slate gray
        alignment=1,
        spaceAfter=25
    )
    
    cert_name_style = ParagraphStyle(
        'CertName',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=28,
        leading=34,
        textColor=colors.HexColor('#4f46e5'), # Indigo/Branding color
        alignment=1,
        spaceAfter=20
    )
    
    cert_body_style = ParagraphStyle(
        'CertBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=colors.HexColor('#334155'),
        alignment=1,
        spaceAfter=30
    )
    
    cert_footer_style = ParagraphStyle(
        'CertFooter',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#475569'),
        alignment=1
    )
    
    content_elements = [
        Spacer(1, 25),
        Paragraph("CERTIFICATE OF COMPLETION", cert_title_style),
        Paragraph("THIS IS PROUDLY PRESENTED TO", cert_subtitle_style),
        Spacer(1, 10),
        Paragraph(user.username.upper(), cert_name_style),
        Spacer(1, 10),
        Paragraph(
            "for successfully completing the intense, preplanned 30-Day Python Full Stack Developer "
            "preparation roadmap. The candidate has achieved 100% completion in the daily study curriculum, "
            "solved Python algorithm & SQL database challenges, and simulated mock technical and behavioral interviews.",
            cert_body_style
        ),
        Spacer(1, 20),
        Paragraph(f"<b>Awarded on:</b> {date_str} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <b>Authority:</b> InterviewPrep Pro Certification Board", cert_footer_style),
        Spacer(1, 25)
    ]
    
    # Wrap in a cell
    wrapper_table = Table([[content_elements]], colWidths=[692])
    wrapper_table.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 4, colors.HexColor('#d4af37')), # Gold outer border
        ('INNERGRID', (0,0), (-1,-1), 1, colors.HexColor('#4f46e5')), # Indigo inner accent border
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#fafafa')), # Soft off-white background
        ('TOPPADDING', (0,0), (-1,-1), 20),
        ('BOTTOMPADDING', (0,0), (-1,-1), 20),
        ('LEFTPADDING', (0,0), (-1,-1), 40),
        ('RIGHTPADDING', (0,0), (-1,-1), 40),
    ]))
    
    story.append(wrapper_table)
    doc.build(story)
    return True

