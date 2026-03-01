import os
import json
import datetime
import re
from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
import logging

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib import colors

# ── Blueprint ──────────────────────────────────────────────────────────────────
voice_bp = Blueprint('voice', __name__)
logger = logging.getLogger(__name__)

# ── Storage paths ──────────────────────────────────────────────────────────────
BASE_DIR        = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'voice_storage')
RECORDINGS_DIR  = os.path.join(BASE_DIR, 'recordings')
TRANSCRIPTS_DIR = os.path.join(BASE_DIR, 'transcripts')
PDF_DIR         = os.path.join(BASE_DIR, 'pdf_reports')
SUMMARIES_DIR   = os.path.join(BASE_DIR, 'summaries')

for d in (RECORDINGS_DIR, TRANSCRIPTS_DIR, PDF_DIR, SUMMARIES_DIR):
    os.makedirs(d, exist_ok=True)


# ══════════════════════════════════════════════════════════════════════════════
# ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@voice_bp.route('/save-voice-recording', methods=['POST'])
def save_voice_recording():
    """Save voice recording audio file."""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({'error': 'No audio file selected'}), 400

    timestamp  = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    filename   = f"{timestamp}_{secure_filename(audio_file.filename)}"
    filepath   = os.path.join(RECORDINGS_DIR, filename)
    audio_file.save(filepath)

    logger.info(f"Voice recording saved: {filename}")
    return jsonify({'success': True, 'filename': filename, 'timestamp': timestamp})


@voice_bp.route('/save-transcript', methods=['POST'])
def save_transcript():
    """
    Accept spoken text, analyse it, generate a PDF report, and return the
    download URL so the frontend can offer a direct download button.
    """
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'No transcript text provided'}), 400

    text            = data['text'].strip()
    transcript_type = data.get('type', 'final')
    raw_ts          = data.get('timestamp', datetime.datetime.now().isoformat())

    try:
        dt = datetime.datetime.fromisoformat(raw_ts.replace('Z', '+00:00'))
    except ValueError:
        dt = datetime.datetime.now()

    ts_str = dt.strftime('%Y%m%d_%H%M%S')

    # ── Analysis ────────────────────────────────────────────────────────────
    analysis = analyze_text(text)

    # ── PDF ─────────────────────────────────────────────────────────────────
    pdf_filename = f"voice_report_{ts_str}.pdf"
    pdf_filepath = os.path.join(PDF_DIR, pdf_filename)
    build_pdf(text, analysis, pdf_filepath, dt)

    # ── JSON backup ─────────────────────────────────────────────────────────
    transcript_data = {
        'text': text, 'type': transcript_type,
        'timestamp': raw_ts, 'analysis': analysis,
        'pdf_file': pdf_filename,
    }
    json_path = os.path.join(TRANSCRIPTS_DIR, f"transcript_{ts_str}.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(transcript_data, f, indent=2, ensure_ascii=False)

    logger.info(f"Transcript + PDF saved: {pdf_filename}")
    return jsonify({
        'success': True,
        'pdf_filename': pdf_filename,
        'download_url': f"/api/voice/download-pdf/{pdf_filename}",
        'analysis': analysis,
        'intelligent_summary': analysis['summary'],
    })


@voice_bp.route('/download-pdf/<filename>', methods=['GET'])
def download_pdf(filename):
    """
    Stream a PDF report back to the browser as an attachment so the user
    can save it to disk.
    """
    filename = secure_filename(filename)          # sanitise path traversal
    if not filename.endswith('.pdf'):
        return jsonify({'error': 'Invalid file type'}), 400

    filepath = os.path.join(PDF_DIR, filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404

    return send_file(
        filepath,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename,
    )


@voice_bp.route('/summarize-answer', methods=['POST'])
def summarize_answer():
    """Return an intelligent text summary (no PDF needed)."""
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'No text provided'}), 400

    analysis = analyze_text(data['text'])
    return jsonify({'summary': analysis['summary'], 'analysis': analysis})


@voice_bp.route('/get-voice-files', methods=['GET'])
def get_voice_files():
    """List all stored recordings, PDFs and transcripts."""
    def _stat(path, filename):
        s = os.stat(path)
        return {
            'filename': filename,
            'size': s.st_size,
            'created': datetime.datetime.fromtimestamp(s.st_ctime).isoformat(),
        }

    files = {
        'recordings': [
            _stat(os.path.join(RECORDINGS_DIR, f), f)
            for f in os.listdir(RECORDINGS_DIR)
            if f.lower().endswith(('.wav', '.mp3', '.m4a', '.webm', '.ogg'))
        ],
        'pdfs': [
            _stat(os.path.join(PDF_DIR, f), f)
            for f in os.listdir(PDF_DIR)
            if f.endswith('.pdf')
        ],
        'transcripts': [
            _stat(os.path.join(TRANSCRIPTS_DIR, f), f)
            for f in os.listdir(TRANSCRIPTS_DIR)
            if f.endswith('.json')
        ],
    }
    return jsonify({'files': files})


# ══════════════════════════════════════════════════════════════════════════════
# TEXT ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def analyze_text(text: str) -> dict:
    """Run all analysis helpers and compile a unified result dict."""
    words     = text.split()
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]

    result = {
        'word_count':    len(words),
        'sentence_count': len(sentences),
        'char_count':    len(text),
        'reading_time':  max(1, len(words) // 200),
        'names':         _extract_names(text),
        'dates':         _extract_dates(text),
        'emails':        _extract_emails(text),
        'phones':        _extract_phones(text),
        'keywords':      _extract_keywords(text),
        'sentiment':     _sentiment(text),
        'topics':        _topics(text),
        'questions':     _questions(text),
        'action_items':  _action_items(text),
    }
    result['summary'] = _make_summary(text, result)
    return result


def _extract_names(text):
    return list(set(re.findall(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', text)))

def _extract_dates(text):
    patterns = [
        r'\b\d{1,2}/\d{1,2}/\d{4}\b',
        r'\b\d{4}-\d{2}-\d{2}\b',
        r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* \d{1,2},? \d{4}\b',
    ]
    dates = []
    for p in patterns:
        dates.extend(re.findall(p, text))
    return list(set(dates))

def _extract_emails(text):
    return list(set(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text)))

def _extract_phones(text):
    return list(set(re.findall(
        r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b', text)))

def _extract_keywords(text):
    stop = {
        'the','a','an','and','or','but','in','on','at','to','for','of','with',
        'by','is','are','was','were','be','been','have','has','had','do','does',
        'did','will','would','could','should','may','might','must','can','this',
        'that','these','those','i','you','he','she','it','we','they','me','him',
        'her','us','them','not','just','also','about','what','which','who',
    }
    freq = {}
    for w in re.findall(r'\b[a-zA-Z]{3,}\b', text.lower()):
        if w not in stop:
            freq[w] = freq.get(w, 0) + 1
    return [w for w, _ in sorted(freq.items(), key=lambda x: x[1], reverse=True)[:10]]

def _sentiment(text):
    pos = {'good','great','excellent','amazing','wonderful','fantastic','love',
           'like','best','happy','pleased','satisfied','perfect','awesome','brilliant'}
    neg = {'bad','terrible','awful','horrible','hate','dislike','worst','sad',
           'angry','frustrated','disappointed','poor','fail','failed','wrong','error'}
    words = text.lower().split()
    p = sum(1 for w in words if w in pos)
    n = sum(1 for w in words if w in neg)
    return 'Positive' if p > n else ('Negative' if n > p else 'Neutral')

def _topics(text):
    buckets = {
        'Business':    ['business','company','work','job','career','meeting','project'],
        'Education':   ['school','university','college','study','learn','course','student'],
        'Technology':  ['computer','software','technology','app','programming','code','digital'],
        'Health':      ['health','doctor','medicine','hospital','medical','fitness','exercise'],
        'Personal':    ['family','friend','personal','life','home','relationship'],
    }
    tl = text.lower()
    return [t for t, kws in buckets.items() if any(k in tl for k in kws)]

def _questions(text):
    return re.findall(r'[A-Z][^.!?]*\?', text)

def _action_items(text):
    hits = []
    for m in re.finditer(
            r'\b(I will|I\'ll|we will|we\'ll|need to|should|must|have to)\b([^.!?]*[.!?])',
            text, re.IGNORECASE):
        item = (m.group(1) + m.group(2)).strip()
        if item:
            hits.append(item)
    return hits

def _make_summary(text: str, a: dict) -> str:
    """Create a beautifully formatted summary for display"""
    lines = [
        "📋 **Report Information:**",
        f"• Word count: {a['word_count']}",
        f"• Sentences: {a['sentence_count']}",
        f"• Reading time: ~{a['reading_time']} minute(s)",
        f"• Sentiment: {a['sentiment']}",
        f"• Characters: {a['char_count']}",
    ]
    
    # Key Findings section
    lines.append("")
    lines.append("🔍 **Key Findings:**")
    
    if a['topics']:
        lines.append(f"• **Topics:** {', '.join(a['topics'])}")
    if a['keywords']:
        lines.append(f"• **Important Keywords:** {', '.join(a['keywords'][:8])}")
    if a['names']:
        lines.append(f"• **Names mentioned:** {', '.join(a['names'][:5])}")
    if a['dates']:
        lines.append(f"• **Dates found:** {', '.join(a['dates'][:5])}")
    if a['emails'] and len(a['emails']) > 0:
        lines.append(f"• **Email addresses:** {len(a['emails'])} found")
    if a['phones'] and len(a['phones']) > 0:
        lines.append(f"• **Phone numbers:** {len(a['phones'])} found")
    if a['questions']:
        lines.append(f"• **Questions detected:** {len(a['questions'])} questions found")
    if a['action_items']:
        lines.append(f"• **Action items:** {len(a['action_items'])} items identified")
    
    return '\n'.join(lines)



# ══════════════════════════════════════════════════════════════════════════════
# PDF BUILDER  (ReportLab Platypus)
# ══════════════════════════════════════════════════════════════════════════════

# Brand colours
C_DARK   = HexColor('#1a1a2e')
C_BLUE   = HexColor('#2874fa')
C_LIGHT  = HexColor('#7e95da')
C_TEXT   = HexColor('#333333')
C_MUTED  = HexColor('#666666')
C_BG     = HexColor('#f5f7ff')


def _styles():
    base = getSampleStyleSheet()

    title = ParagraphStyle(
        'VTitle', parent=base['Title'],
        textColor=C_DARK, fontSize=22, spaceAfter=4,
    )
    h1 = ParagraphStyle(
        'VH1', parent=base['Heading1'],
        textColor=C_BLUE, fontSize=14, spaceBefore=14, spaceAfter=6,
    )
    h2 = ParagraphStyle(
        'VH2', parent=base['Heading2'],
        textColor=C_LIGHT, fontSize=11, spaceBefore=8, spaceAfter=4,
    )
    body = ParagraphStyle(
        'VBody', parent=base['Normal'],
        textColor=C_TEXT, fontSize=11, leading=17,
    )
    meta = ParagraphStyle(
        'VMeta', parent=body,
        textColor=C_MUTED, fontSize=10, leading=15, leftIndent=12,
    )
    bullet = ParagraphStyle(
        'VBullet', parent=body,
        leftIndent=16, firstLineIndent=-12, spaceAfter=4,
    )
    transcript = ParagraphStyle(
        'VTranscript', parent=body,
        fontSize=11, leading=18, textColor=C_TEXT,
        leftIndent=8, spaceAfter=8,
    )
    return dict(title=title, h1=h1, h2=h2, body=body,
                meta=meta, bullet=bullet, transcript=transcript)


def build_pdf(text: str, analysis: dict, filepath: str, dt: datetime.datetime):
    """
    Build a professional PDF voice-analysis report and write it to *filepath*.
    Falls back to a plain-canvas PDF if anything goes wrong.
    """
    try:
        doc = SimpleDocTemplate(
            filepath, pagesize=letter,
            leftMargin=0.85*inch, rightMargin=0.85*inch,
            topMargin=0.85*inch, bottomMargin=0.75*inch,
        )
        S   = _styles()
        story = []

        # ── Title block ──────────────────────────────────────────────────────
        story.append(Paragraph("Voice Analysis Report", S['title']))
        story.append(HRFlowable(width='100%', thickness=2,
                                color=C_BLUE, spaceAfter=10))

        # ── Metadata table ───────────────────────────────────────────────────
        story.append(Paragraph("Report Information", S['h1']))
        meta_rows = [
            ["Generated",     datetime.datetime.now().strftime('%B %d, %Y  at  %I:%M %p')],
            ["Word count",    str(analysis['word_count'])],
            ["Sentences",     str(analysis['sentence_count'])],
            ["Reading time",  f"~{analysis['reading_time']} minute(s)"],
            ["Sentiment",     analysis['sentiment']],
            ["Characters",    str(analysis['char_count'])],
        ]
        meta_table = Table(meta_rows, colWidths=[1.6*inch, 4.6*inch])
        meta_table.setStyle(TableStyle([
            ('FONTNAME',  (0,0), (-1,-1), 'Helvetica'),
            ('FONTSIZE',  (0,0), (-1,-1), 10),
            ('FONTNAME',  (0,0), (0,-1),  'Helvetica-Bold'),
            ('TEXTCOLOR', (0,0), (0,-1),  C_DARK),
            ('TEXTCOLOR', (1,0), (1,-1),  C_TEXT),
            ('ROWBACKGROUNDS', (0,0), (-1,-1), [C_BG, colors.white]),
            ('TOPPADDING',   (0,0), (-1,-1), 5),
            ('BOTTOMPADDING',(0,0), (-1,-1), 5),
            ('LEFTPADDING',  (0,0), (-1,-1), 8),
            ('GRID', (0,0), (-1,-1), 0.3, colors.lightgrey),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 14))

        # ── Key Findings ─────────────────────────────────────────────────────
        story.append(Paragraph("Key Findings", S['h1']))
        findings = []
        if analysis.get('topics'):
            findings.append(f"<b>Topics:</b>  {', '.join(analysis['topics'])}")
        if analysis.get('names'):
            findings.append(f"<b>Names mentioned:</b>  {', '.join(analysis['names'])}")
        if analysis.get('dates'):
            findings.append(f"<b>Dates found:</b>  {', '.join(analysis['dates'])}")
        if analysis.get('emails'):
            findings.append(f"<b>Email addresses:</b>  {len(analysis['emails'])} found")
        if analysis.get('phones'):
            findings.append(f"<b>Phone numbers:</b>  {len(analysis['phones'])} found")
        if not findings:
            findings.append("No specific named entities detected.")

        for f in findings:
            story.append(Paragraph(f"\u2022  {f}", S['bullet']))
        story.append(Spacer(1, 8))

        # ── Keywords ─────────────────────────────────────────────────────────
        if analysis.get('keywords'):
            story.append(Paragraph("Important Keywords", S['h1']))
            story.append(Paragraph(
                ',  '.join(analysis['keywords']), S['meta']))
            story.append(Spacer(1, 8))

        # ── Questions ────────────────────────────────────────────────────────
        if analysis.get('questions'):
            story.append(Paragraph("Questions Detected", S['h1']))
            for i, q in enumerate(analysis['questions'][:6], 1):
                story.append(Paragraph(f"{i}.  {q.strip()}", S['bullet']))
            story.append(Spacer(1, 8))

        # ── Action Items ─────────────────────────────────────────────────────
        if analysis.get('action_items'):
            story.append(Paragraph("Action Items", S['h1']))
            for i, a in enumerate(analysis['action_items'][:6], 1):
                story.append(Paragraph(f"{i}.  {a.strip()}", S['bullet']))
            story.append(Spacer(1, 8))

        # ── Full Transcript ───────────────────────────────────────────────────
        story.append(HRFlowable(width='100%', thickness=1,
                                color=C_LIGHT, spaceBefore=10, spaceAfter=10))
        story.append(Paragraph("Complete Transcript", S['h1']))

        if text:
            for sentence in re.split(r'(?<=[.!?])\s+', text):
                sentence = sentence.strip()
                if sentence:
                    story.append(Paragraph(sentence, S['transcript']))
        else:
            story.append(Paragraph(
                "<i>No transcript content available.</i>", S['meta']))

        # ── Footer callback ───────────────────────────────────────────────────
        def _footer(canvas, doc):
            canvas.saveState()
            canvas.setFont('Helvetica', 8)
            canvas.setFillColor(C_MUTED)
            canvas.drawString(0.85*inch, 0.45*inch,
                              f"Voice Analysis Report  \u2022  Page {doc.page}")
            canvas.restoreState()

        doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
        logger.info(f"PDF built: {filepath}")

    except Exception as exc:
        logger.error(f"PDF build failed ({exc}); falling back to simple PDF.")
        _simple_pdf_fallback(text, filepath)


def _simple_pdf_fallback(text: str, filepath: str):
    """Minimal plain-canvas PDF — only used when the main builder crashes."""
    from reportlab.pdfgen import canvas as cv_mod
    c = cv_mod.Canvas(filepath, pagesize=letter)
    w, h = letter
    c.setFont('Helvetica-Bold', 16)
    c.drawString(50, h - 60, 'Voice Transcript Report')
    c.setFont('Helvetica', 10)
    c.drawString(50, h - 80,
                 f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    c.setFont('Helvetica', 11)
    y = h - 110
    for line in text.split('\n'):
        while len(line) > 90:
            c.drawString(50, y, line[:90])
            line = line[90:]
            y -= 16
            if y < 60:
                c.showPage(); y = h - 60
        if y < 60:
            c.showPage(); y = h - 60
        c.drawString(50, y, line)
        y -= 16
    c.save()
    logger.info(f"Fallback PDF written: {filepath}")