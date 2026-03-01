"""
Smart response generator that answers questions directly from context
"""
import re
from typing import List, Dict


def extract_answer_from_context(query: str, context: str) -> str:
    """
    Extract specific answer based on the question asked
    """
    query_lower = query.lower()
    
    # Voice/Audio analysis questions
    if any(word in query_lower for word in ['voice', 'audio', 'transcript', 'recording', 'analysis report', 'sentiment']):
        return extract_voice_analysis(context)
    
    # Education questions
    elif any(word in query_lower for word in ['education', 'degree', 'college', 'university', 'study', 'studied']):
        return extract_education(context)
    
    # Skills questions
    elif any(word in query_lower for word in ['skill', 'technology', 'programming', 'language', 'tool']):
        return extract_skills(context)
    
    # Projects questions
    elif any(word in query_lower for word in ['project', 'work', 'developed', 'built', 'created']):
        return extract_projects(context)
    
    # Experience questions
    elif any(word in query_lower for word in ['experience', 'job', 'work experience', 'internship']):
        return extract_experience(context)
    
    # Certificates questions
    elif any(word in query_lower for word in ['certificate', 'certification', 'award', 'achievement']):
        return extract_certificates(context)
    
    # Contact/Personal info
    elif any(word in query_lower for word in ['contact', 'email', 'phone', 'linkedin', 'github']):
        return extract_contact(context)
    
    # Summary/About questions
    elif any(word in query_lower for word in ['summary', 'about', 'who is', 'tell me about', 'main topic']):
        return extract_summary(context)
    
    # Default: extract key points
    else:
        return extract_key_points_smart(context, query)


def extract_voice_analysis(context: str) -> str:
    """Extract and format voice/audio analysis information"""
    response = "📋 **Voice Analysis Summary:**\n\n"
    
    # Clean up the context
    clean_context = context.strip()
    
    # Extract Report Information section
    report_info_match = re.search(r'Report Information[:\s]+(.*?)(?=Key Findings|$)', clean_context, re.IGNORECASE | re.DOTALL)
    if report_info_match:
        response += "📊 **Report Information:**\n"
        info_text = report_info_match.group(1).strip()
        lines = [l.strip() for l in info_text.split('\n') if l.strip()]
        for line in lines[:6]:  # Limit to 6 items
            response += f"• {line}\n"
        response += "\n"
    
    # Extract Key Findings section
    findings_match = re.search(r'Key Findings[:\s]+(.*?)(?=Questions|Complete|$)', clean_context, re.IGNORECASE | re.DOTALL)
    if findings_match:
        response += "🔍 **Key Findings:**\n"
        findings_text = findings_match.group(1).strip()
        lines = [l.strip() for l in findings_text.split('\n') if l.strip() and len(l.strip()) > 5]
        for line in lines[:8]:
            response += f"• {line}\n"
        response += "\n"
    
    # Extract Keywords
    keywords_match = re.search(r'[Ii]mportant Keywords[:\s]+(.*?)(?=Questions|Action|Complete|$)', clean_context, re.DOTALL)
    if keywords_match:
        response += "🔑 **Important Keywords:**\n"
        keywords_text = keywords_match.group(1).strip()
        # Split by comma and create list
        keywords = [k.strip() for k in keywords_text.split(',') if k.strip()]
        for keyword in keywords[:8]:
            response += f"• {keyword}\n"
        response += "\n"
    
    # Extract Questions if present
    questions_match = re.search(r'Questions[:\s]+(.*?)(?=Action|Complete|$)', clean_context, re.IGNORECASE | re.DOTALL)
    if questions_match:
        response += "❓ **Questions Detected:**\n"
        questions_text = questions_match.group(1).strip()
        lines = [l.strip() for l in questions_text.split('\n') if l.strip()]
        for line in lines[:5]:
            response += f"• {line}\n"
        response += "\n"
    
    # Extract first part of transcript
    transcript_match = re.search(r'Complete Transcript[:\s]+(.*?)$', clean_context, re.IGNORECASE | re.DOTALL)
    if transcript_match:
        response += "📝 **Transcript Preview:**\n"
        transcript_text = transcript_match.group(1).strip()
        # Get first 2-3 sentences
        sentences = re.split(r'[.!?]+', transcript_text)
        for sentence in sentences[:2]:
            if sentence.strip() and len(sentence.strip()) > 10:
                response += f"• {sentence.strip()}\n"
    
    return response


def extract_education(context: str) -> str:
    """Extract education information"""
    response = "🎓 **Education Background:**\n\n"
    
    # Look for education patterns
    education_patterns = [
        r'B\.?Tech[^\n]*',
        r'Bachelor[^\n]*',
        r'Master[^\n]*',
        r'M\.?Tech[^\n]*',
        r'Intermediate[^\n]*',
        r'SSC[^\n]*',
        r'CGPA[^\n]*'
    ]
    
    found_items = []
    for pattern in education_patterns:
        matches = re.findall(pattern, context, re.IGNORECASE)
        for match in matches:
            clean = match.strip()
            if clean and clean not in found_items and len(clean) > 10:
                found_items.append(clean)
    
    if found_items:
        for item in found_items[:5]:  # Limit to 5 items
            response += f"🏫 {item}\n"
    else:
        response += "❌ No education information found in the document\n"
    
    return response

def extract_skills(context: str) -> str:
    """Extract ONLY skills information - no extra content"""
    response = "💻 **Technical Skills:**\n\n"
    
    # Debug: Show what we're looking for
    skills_found = False
    all_skills = []
    
    # Look for any line containing skills - be more flexible
    lines = context.split('\n')
    for line in lines:
        line = line.strip()
        
        # Programming Languages pattern
        if 'Programming Languages' in line:
            skills_found = True
            # Extract everything after "Programming Languages"
            parts = line.split('Programming Languages', 1)
            if len(parts) > 1:
                skills_part = parts[1].strip()
                # Clean up and split
                skills_part = re.sub(r'^[:\s]+', '', skills_part)  # Remove : and spaces
                skills_part = re.split(r'(?:Web Technologies|Databases|Tools|Frameworks|PROJECTS)', skills_part, flags=re.IGNORECASE)[0]
                langs = [l.strip() for l in skills_part.split(',') if l.strip() and len(l.strip()) < 25]
                if langs:
                    all_skills.extend([f"💻 **Programming Languages:** {', '.join(langs)}"])
        
        # Web Technologies pattern
        elif 'Web Technologies' in line:
            skills_found = True
            parts = line.split('Web Technologies', 1)
            if len(parts) > 1:
                skills_part = parts[1].strip()
                skills_part = re.sub(r'^[:\s]+', '', skills_part)
                skills_part = re.split(r'(?:Databases|Tools|Frameworks|PROJECTS)', skills_part, flags=re.IGNORECASE)[0]
                techs = [t.strip() for t in skills_part.split(',') if t.strip() and len(t.strip()) < 25]
                if techs:
                    all_skills.extend([f"🌐 **Web Technologies:** {', '.join(techs)}"])
        
        # Databases pattern
        elif 'Databases' in line and 'Tools' not in line and 'Frameworks' not in line:
            skills_found = True
            parts = line.split('Databases', 1)
            if len(parts) > 1:
                skills_part = parts[1].strip()
                skills_part = re.sub(r'^[:\s]+', '', skills_part)
                skills_part = re.split(r'(?:Tools|Frameworks|PROJECTS)', skills_part, flags=re.IGNORECASE)[0]
                dbs = [d.strip() for d in skills_part.split(',') if d.strip() and len(d.strip()) < 25]
                if dbs:
                    all_skills.extend([f"🗄️ **Databases:** {', '.join(dbs)}"])
        
        # Tools/Frameworks pattern
        elif 'Tools' in line or 'Frameworks' in line:
            skills_found = True
            # Find the tools part
            if 'ToolsFrameworks' in line:
                parts = line.split('ToolsFrameworks', 1)
            elif 'Tools' in line:
                parts = line.split('Tools', 1)
            else:
                parts = line.split('Frameworks', 1)
            
            if len(parts) > 1:
                skills_part = parts[1].strip()
                skills_part = re.sub(r'^[:\s]+', '', skills_part)
                skills_part = re.split(r'(?:PROJECTS)', skills_part, flags=re.IGNORECASE)[0]
                tools = [t.strip() for t in skills_part.split(',') if t.strip() and len(t.strip()) < 25]
                if tools:
                    all_skills.extend([f"🛠️ **Tools & Frameworks:** {', '.join(tools)}"])
    
    # Add all found skills to response
    if all_skills:
        for skill in all_skills:
            response += f"• {skill}\n"
    elif skills_found:
        response += "• ❌ Skills section found but no specific skills extracted\n"
    else:
        response += "• ❌ No technical skills found in the document\n"
    
    return response


def extract_projects(context: str) -> str:
    """Extract project information"""
    response = "🚀 **Projects:**\n\n"
    
    # Find project sections
    project_pattern = r'([A-Z][^:]+(?:Store|System|Website|Application|Platform))[:\s]*\n?Technologies Used[:\s]*([^\n]+)'
    matches = re.findall(project_pattern, context, re.IGNORECASE)
    
    if matches:
        for i, (project_name, technologies) in enumerate(matches[:3], 1):  # Limit to 3 projects
            response += f"**💡 {i}. {project_name.strip()}**\n"
            response += f"   ⚙️ Technologies: {technologies.strip()}\n\n"
    else:
        # Fallback: look for any project mentions
        lines = context.split('\n')
        for line in lines:
            if 'project' in line.lower() and len(line) > 20:
                response += f"💼 {line.strip()}\n"
    
    return response


def extract_experience(context: str) -> str:
    """Extract work experience"""
    response = "💼 **Work Experience:**\n\n"
    
    # Look for experience patterns
    exp_patterns = [
        r'(?:Intern|Developer|Engineer|Analyst)[^\n]*',
        r'(?:Company|Organization)[:\s]+[^\n]+'
    ]
    
    found = False
    for pattern in exp_patterns:
        matches = re.findall(pattern, context, re.IGNORECASE)
        for match in matches[:3]:
            response += f"🏢 {match.strip()}\n"
            found = True
    
    if not found:
        response += "❌ No work experience information found in the document\n"
    
    return response


def extract_certificates(context: str) -> str:
    """Extract certificates"""
    response = "🏆 **Certificates & Achievements:**\n\n"
    
    # Find CERTIFICATES section
    cert_section = re.search(r'CERTIFICATES?[:\s]+(.*?)(?:PROJECTS?|EXPERIENCE|EDUCATION|$)', context, re.IGNORECASE | re.DOTALL)
    
    if cert_section:
        cert_text = cert_section.group(1).strip()
        
        # Split by lines and extract certificate info
        lines = cert_text.split('\n')
        current_cert = None
        
        for line in lines[:20]:  # Limit to first 20 lines of cert section
            line = line.strip()
            if not line or len(line) < 5:
                continue
            
            # Skip if it's clearly a project line
            if any(word in line.lower() for word in ['technologies used', 'project overview', 'key features', 'user functionality']):
                break
            
            # Check if it's a certificate name
            if any(word in line for word in ['AWS', 'Microsoft', 'Google', 'Oracle', 'Linguaskill', 'Certificate', 'Certification']):
                if current_cert:
                    response += f"🎖️ {current_cert}\n"
                current_cert = line
            elif 'Issued by' in line or 'Conducted by' in line:
                if current_cert:
                    response += f"🎖️ {current_cert}\n   📋 {line}\n"
                    current_cert = None
                else:
                    response += f"📋 {line}\n"
        
        # Add last certificate if exists
        if current_cert:
            response += f"🎖️ {current_cert}\n"
    else:
        # Fallback: look for specific certificate patterns
        cert_patterns = [
            r'AWS Certified[^\n]+',
            r'Microsoft Certified[^\n]+',
            r'Google[^\n]+Certificate[^\n]+',
            r'Linguaskill[^\n]+'
        ]
        
        found = False
        for pattern in cert_patterns:
            matches = re.findall(pattern, context, re.IGNORECASE)
            for match in matches:
                response += f"🎖️ {match.strip()}\n"
                found = True
        
        if not found:
            response += "❌ No certificates found in the document\n"
    
    return response


def extract_contact(context: str) -> str:
    """Extract contact information"""
    response = "📧 **Contact Information:**\n\n"
    
    # Email
    email_match = re.search(r'[\w\.\-]+@[\w\.\-]+\.\w+', context)
    if email_match:
        response += f"📬 Email: {email_match.group()}\n"
    
    # Phone
    phone_match = re.search(r'\d{10}|\d{3}[-.\s]\d{3}[-.\s]\d{4}', context)
    if phone_match:
        response += f"📞 Phone: {phone_match.group()}\n"
    
    # LinkedIn
    linkedin_match = re.search(r'linkedin\.com[^\s]+', context, re.IGNORECASE)
    if linkedin_match:
        response += f"💼 LinkedIn: {linkedin_match.group()}\n"
    
    # GitHub
    github_match = re.search(r'github\.com[^\s]+', context, re.IGNORECASE)
    if github_match:
        response += f"💻 GitHub: {github_match.group()}\n"
    
    return response


def extract_summary(context: str) -> str:
    """Extract summary/about information"""
    response = "📋 **Document Summary:**\n\n"
    
    # Remove page/chunk markers for cleaner summary
    clean_context = re.sub(r'From [^\n]+\(Chunk \d+\):\s*', '', context)
    clean_context = re.sub(r'Page \d+:\s*', '', clean_context)
    
    # Look for SUMMARY section
    summary_match = re.search(r'SUMMARY[:\s]+([^A-Z]{50,500})', clean_context, re.IGNORECASE)
    
    if summary_match:
        summary_text = summary_match.group(1).strip()
        # Split into sentences and show key points
        sentences = re.split(r'[.!?]+', summary_text)
        for sentence in sentences[:4]:  # First 4 sentences
            if sentence.strip() and len(sentence.strip()) > 20:
                response += f"• {sentence.strip()}\n"
    else:
        # Extract first few meaningful lines as key points
        lines = clean_context.split('\n')
        key_count = 0
        for line in lines:
            line = line.strip()
            if len(line) > 30 and key_count < 5 and not line.startswith('---'):
                response += f"• {line}\n"
                key_count += 1
        
        if key_count == 0:
            response += "• ❌ No summary information found. Try asking a more specific question.\n"
    
    return response


def extract_key_points_smart(context: str, query: str) -> str:
    """Smart extraction of SHORT key points with proper formatting"""
    response = "📄 **Answer from Document:**\n\n"
    
    query_lower = query.lower()
    
    # Remove "From ... (Chunk X):" and "Page X:" prefixes
    clean_context = re.sub(r'From [^\n]+\(Chunk \d+\):\s*', '', context)
    clean_context = re.sub(r'Page \d+:\s*', '', clean_context)
    
    # For "day X" queries
    if 'day' in query_lower and any(char.isdigit() for char in query_lower):
        day_num = re.search(r'\d+', query_lower).group()
        # Look for the day number - try multiple patterns
        for line in clean_context.split('\n'):
            line_stripped = line.strip()
            # Pattern 1: "1 Arrays - Part 1 Basic..."
            # Pattern 2: "Day 1 Arrays..."
            if (line_stripped.startswith(day_num + ' ') or 
                line_stripped.startswith('Day ' + day_num) or
                re.match(rf'^{day_num}\s+\w', line_stripped)):
                response += f"📅 **Day {day_num}:**\n\n• {line_stripped}\n"
                return response
        response += "• ❌ Day not found in document\n"
        return response
    
    # For "full information" queries - show more content
    if any(word in query_lower for word in ['full information', 'all information', 'complete information', 'everything', 'summarize', 'summary']):
        max_lines = 15  # Show up to 15 lines for full info
    else:
        max_lines = 6  # Default: 6 lines
    
    # Extract meaningful lines with proper formatting
    lines = clean_context.split('\n')
    key_points = []
    
    for line in lines:
        line = line.strip()
        # Filter out very short lines and formatting artifacts
        if len(line) > 15 and line and not line.startswith('---'):
            if len(line) > 200:
                line = line[:197] + "..."
            key_points.append(line)
            if len(key_points) >= max_lines:
                break
    
    if key_points:
        for point in key_points:
            response += f"• {point}\n"
    else:
        response += "• ❌ No information found in the document. Please try a more specific question.\n"
    
    return response
