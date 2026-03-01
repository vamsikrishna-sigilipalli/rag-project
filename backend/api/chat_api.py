from flask import Blueprint, request, jsonify
from utils.response_utils import ResponseUtils
from shared_services import knowledge_service, rag_service, text_processor
import logging
import os
import json
from config import Config

# ── Blueprint & Logger ────────────────────────────────────────────────────────

chat_bp = Blueprint("chat", __name__)
logger = logging.getLogger(__name__)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _extract_sources(context: str) -> list[str]:
    """Parse unique source names from RAG context lines that begin with 'From '."""
    sources = []
    for line in context.split("\n"):
        if line.startswith("From "):
            source = line.split(":")[0].replace("From ", "").strip()
            if source and source not in sources:
                sources.append(source)
    return sources


def _get_context(query: str) -> str:
    """Return RAG context for *query*, or an empty string when no docs are loaded."""
    if rag_service.get_document_count() == 0:
        return ""
    return rag_service.get_context_for_query(query, text_processor, k=10)


def _get_voice_analysis_summary() -> str:
    """Get the latest voice analysis summary from transcripts"""
    try:
        transcripts_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'voice_storage', 'transcripts')
        if not os.path.exists(transcripts_dir):
            return ""
        
        # Get the most recent transcript file
        transcript_files = [f for f in os.listdir(transcripts_dir) if f.endswith('.json')]
        if not transcript_files:
            return ""
        
        # Sort by modification time and get the latest
        latest_file = max(
            [os.path.join(transcripts_dir, f) for f in transcript_files],
            key=os.path.getmtime
        )
        
        # Read the transcript
        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
            # Check if analysis exists
            if 'analysis' in data:
                analysis = data['analysis']
                
                # Format the analysis into readable voice summary
                response = _format_voice_analysis(analysis, data.get('text', ''))
                return response
        
        return ""
    except Exception as e:
        logger.warning(f"Could not retrieve voice analysis: {e}")
        return ""


def _format_voice_analysis(analysis: dict, transcript_text: str) -> str:
    """Format analysis data into readable voice summary"""
    lines = [
        "📋 **Report Information:**",
        f"• Word count: {analysis.get('word_count', 0)}",
        f"• Sentences: {analysis.get('sentence_count', 0)}",
        f"• Reading time: ~{analysis.get('reading_time', 1)} minute(s)",
        f"• Sentiment: {analysis.get('sentiment', 'Neutral')}",
        f"• Characters: {analysis.get('char_count', 0)}",
    ]
    
    # Key Findings section
    lines.append("")
    lines.append("🔍 **Key Findings:**")
    
    if analysis.get('topics'):
        lines.append(f"• **Topics:** {', '.join(analysis['topics'])}")
    if analysis.get('keywords'):
        keywords = analysis['keywords'][:8] if isinstance(analysis['keywords'], list) else []
        if keywords:
            lines.append(f"• **Important Keywords:** {', '.join(keywords)}")
    if analysis.get('names'):
        lines.append(f"• **Names mentioned:** {', '.join(analysis['names'][:5])}")
    if analysis.get('dates'):
        lines.append(f"• **Dates found:** {', '.join(analysis['dates'][:5])}")
    if analysis.get('emails') and len(analysis['emails']) > 0:
        lines.append(f"• **Email addresses:** {len(analysis['emails'])} found")
    if analysis.get('phones') and len(analysis['phones']) > 0:
        lines.append(f"• **Phone numbers:** {len(analysis['phones'])} found")
    if analysis.get('questions'):
        lines.append(f"• **Questions detected:** {len(analysis['questions'])} questions found")
    if analysis.get('action_items'):
        lines.append(f"• **Action items:** {len(analysis['action_items'])} items identified")
    
    # Add transcript preview
    if transcript_text:
        lines.append("")
        lines.append("📝 **Transcript Preview:**")
        # Get first 2-3 sentences
        import re
        sentences = re.split(r'[.!?]+', transcript_text)
        for sentence in sentences[:2]:
            if sentence.strip() and len(sentence.strip()) > 10:
                lines.append(f"• {sentence.strip()}")
    
    return '\n'.join(lines)


# ── Routes ────────────────────────────────────────────────────────────────────

@chat_bp.route("/ask", methods=["POST"])
def ask_question():
    """
    POST /ask
    Body : { "query": "<user question>" }
    Returns a generated answer with optional source references.
    """
    try:
        data = request.get_json(silent=True)

        # ── Validate input ────────────────────────────────────────────────────
        if not data or "query" not in data:
            return jsonify(ResponseUtils.error_response("Query is required")), 400

        query = data["query"].strip()

        if not query:
            return jsonify(ResponseUtils.error_response("Query cannot be empty")), 400

        logger.info("Received query: %s", query)

        # ── Check if this is a voice analysis question ────────────────────────
        query_lower = query.lower()
        if any(word in query_lower for word in ['voice', 'audio', 'recording', 'transcript', 'analysis', 'tell me about voice']):
            # Try to get voice analysis summary
            voice_summary = _get_voice_analysis_summary()
            if voice_summary:
                return jsonify(ResponseUtils.success_response(
                    {
                        "response": voice_summary,
                        "sources": [],
                        "has_context": True,
                    },
                    "Voice analysis retrieved successfully",
                ))

        # ── Build context & generate response ─────────────────────────────────
        context  = _get_context(query)
        response = knowledge_service.generate_response(query, context)
        sources  = _extract_sources(context) if context else []

        # ── Return result ─────────────────────────────────────────────────────
        return jsonify(ResponseUtils.success_response(
            {
                "response":    response,
                "sources":     sources,
                "has_context": bool(context),
            },
            "Response generated successfully",
        ))

    except Exception as exc:
        logger.exception("Unhandled error in ask_question: %s", exc)
        return jsonify(ResponseUtils.error_response("Internal server error", 500)), 500


@chat_bp.route("/health", methods=["GET"])
def health_check():
    """
    GET /health
    Returns service health status and document counts.
    """
    return jsonify(ResponseUtils.success_response(
        {
            "status":               "healthy",
            "service":              "KLU RAG Chatbot",
            "documents_processed":  rag_service.get_document_count(),
            "knowledge_base_docs":  len(knowledge_service.get_all_documents()),
        },
        "Service is running",
    ))