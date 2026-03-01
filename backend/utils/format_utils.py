"""
Utility functions for formatting AI responses
"""
import re
from typing import List


def format_as_bullet_points(context: str, query: str) -> str:
    """
    Format document context into clean bullet points
    """
    if not context:
        return ""
    
    # Split context by chunks (separated by "From ... (Chunk X):")
    chunks = re.split(r'From [^:]+:\n', context)
    chunks = [c.strip() for c in chunks if c.strip()]
    
    # Extract key information and format as bullets
    formatted_response = "📄 **Information from your documents:**\n\n"
    
    for chunk in chunks:
        # Split into sentences
        sentences = re.split(r'[.!?]+', chunk)
        sentences = [s.strip() for s in sentences if s.strip() and len(s) > 20]
        
        # Add as bullet points
        for sentence in sentences[:5]:  # Limit to 5 key points per chunk
            if sentence:
                formatted_response += f"• {sentence}\n"
    
    return formatted_response


def extract_key_points(text: str, max_points: int = 10) -> List[str]:
    """
    Extract key points from text
    """
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s) > 15]
    
    # Filter out noise and keep meaningful sentences
    key_points = []
    for sentence in sentences:
        # Skip very short or very long sentences
        if 20 < len(sentence) < 300:
            key_points.append(sentence)
        
        if len(key_points) >= max_points:
            break
    
    return key_points


def format_resume_skills(context: str) -> str:
    """
    Format resume skills in a structured way - extract only once
    """
    response = "🎯 **Skills & Qualifications:**\n\n"
    
    # Extract only the first occurrence to avoid repetition
    lines = context.split('\n')
    seen_sections = set()
    
    for line in lines:
        # Programming Languages
        if "Programming Languages" in line and "Programming Languages" not in seen_sections:
            seen_sections.add("Programming Languages")
            response += "**Programming Languages:**\n"
            prog_match = re.search(r'Programming Languages[:\s]+([^\n]+)', line, re.IGNORECASE)
            if prog_match:
                langs = prog_match.group(1).split(',')
                for lang in langs[:10]:  # Limit to avoid repetition
                    if lang.strip():
                        response += f"  • {lang.strip()}\n"
            response += "\n"
        
        # Web Technologies
        elif "Web Technologies" in line and "Web Technologies" not in seen_sections:
            seen_sections.add("Web Technologies")
            response += "**Web Technologies:**\n"
            tech_match = re.search(r'Web Technologies[:\s]+([^\n]+)', line, re.IGNORECASE)
            if tech_match:
                techs = tech_match.group(1).split(',')
                for tech in techs[:10]:
                    if tech.strip():
                        response += f"  • {tech.strip()}\n"
            response += "\n"
        
        # Databases
        elif "Databases" in line and "Databases" not in seen_sections:
            seen_sections.add("Databases")
            response += "**Databases:**\n"
            db_match = re.search(r'Databases[:\s]+([^\n]+)', line, re.IGNORECASE)
            if db_match:
                dbs = db_match.group(1).split(',')
                for db in dbs[:10]:
                    if db.strip():
                        response += f"  • {db.strip()}\n"
            response += "\n"
        
        # Tools/Frameworks
        elif ("Tools" in line or "Frameworks" in line) and "Tools" not in seen_sections:
            seen_sections.add("Tools")
            response += "**Tools & Frameworks:**\n"
            tools_match = re.search(r'Tools[/\\]?Frameworks[:\s]+([^\n]+)', line, re.IGNORECASE)
            if tools_match:
                tools = tools_match.group(1).split(',')
                for tool in tools[:10]:
                    if tool.strip():
                        response += f"  • {tool.strip()}\n"
            response += "\n"
    
    return response
