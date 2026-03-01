from typing import Dict, List, Any, Optional
import logging
from models.document import Document, DocumentChunk
from utils.smart_response import extract_answer_from_context
import re

logger = logging.getLogger(__name__)


class KnowledgeService:
    """Knowledge Base Management Service"""
    def __init__(self):
        self.documents: Dict[str, Document] = {}
        self.klu_knowledge = self._initialize_klu_knowledge()

    def _initialize_klu_knowledge(self) -> Dict[str, Any]:
        """Initialize KLU-specific knowledge base"""
        return {
            "university_info": {
                "name": "Koneru Lakshmaiah University",
                "location": "Vaddeswaram, Guntur District, Andhra Pradesh, India",
                "established": "1980",
                "type": "Private University",
                "accreditation": "NAAC A++ Grade, UGC recognized"
            },
            "courses": {
                "undergraduate": [
                    "B.Tech in Computer Science, Electronics, Mechanical, Civil, Electrical",
                    "BBA, B.Com, B.Sc in various specializations",
                    "B.Pharm, B.Arch"
                ],
                "postgraduate": [
                    "M.Tech in various engineering specializations",
                    "MBA, MCA, M.Sc, M.Com",
                    "M.Pharm, M.Arch"
                ],
                "doctoral": [
                    "Ph.D in Engineering, Management, Sciences, Pharmacy"
                ]
            },
            "admissions": {
                "engineering": "Through KLUEEE (KLU Engineering Entrance Exam) or AP EAMCET",
                "management": "Through KLUCET or CAT/MAT/CMAT scores",
                "pharmacy": "Through KLUCET or AP PGECET",
                "general": "Based on academic merit and entrance exams"
            },
            "facilities": [
                "Modern classrooms with digital boards",
                "State-of-the-art laboratories",
                "Central library with digital resources",
                "Hostels for boys and girls",
                "Sports complex and gymnasium",
                "Medical facilities and cafeteria"
            ],
            "placements": {
                "top_companies": ["TCS", "Infosys", "Wipro", "Accenture", "Amazon", "Microsoft", "IBM", "Capgemini"],
                "average_package": "4-6 LPA for undergraduates",
                "highest_package": "Up to 45 LPA (varies by department)",
                "training": "Dedicated placement cell with training programs"
            },
            "research": {
                "centers": [
                    "Center for Advanced Research in Engineering",
                    "Center for Business Analytics",
                    "Center for Pharmaceutical Research",
                    "Center for Computational Sciences"
                ],
                "publications": "Numerous publications in reputed international journals",
                "projects": "Funded research projects from DST, AICTE, UGC"
            }
        }

    def add_document(self, document: Document):
        """Add a document to knowledge base"""
        self.documents[document.id] = document
        logger.info(f"Added document to knowledge base: {document.filename}")

    def get_document(self, document_id: str) -> Optional[Document]:
        """Get document by ID"""
        return self.documents.get(document_id)

    def get_all_documents(self) -> List[Document]:
        """Get all documents"""
        return list(self.documents.values())

    def delete_document(self, document_id: str) -> bool:
        """Delete document from knowledge base"""
        if document_id in self.documents:
            del self.documents[document_id]
            logger.info(f"Deleted document: {document_id}")
            return True
        return False

    def search_klu_knowledge(self, query: str) -> Dict[str, Any]:
        """Search KLU-specific knowledge"""
        query_lower = query.lower()
        results = {}

        # Search in university info
        if any(keyword in query_lower for keyword in ['klu', 'university', 'college', 'koneru']):
            results['university_info'] = self.klu_knowledge['university_info']

        # Search in courses
        if any(keyword in query_lower for keyword in ['course', 'program', 'b.tech', 'm.tech', 'mba', 'degree']):
            results['courses'] = self.klu_knowledge['courses']

        # Search in admissions
        if any(keyword in query_lower for keyword in ['admission', 'admit', 'apply', 'entrance', 'exam']):
            results['admissions'] = self.klu_knowledge['admissions']

        # Search in placements
        if any(keyword in query_lower for keyword in ['placement', 'job', 'career', 'company', 'package', 'salary']):
            results['placements'] = self.klu_knowledge['placements']

        # Search in facilities
        if any(keyword in query_lower for keyword in ['facility', 'hostel', 'library', 'lab', 'sports', 'campus']):
            results['facilities'] = self.klu_knowledge['facilities']

        # Search in research
        if any(keyword in query_lower for keyword in ['research', 'project', 'publication', 'funding']):
            results['research'] = self.klu_knowledge['research']

        return results

    def generate_response(self, query: str, context: str = "") -> str:
        """Generate intelligent response combining knowledge base and context"""

        # Get KLU-specific knowledge
        klu_info = self.search_klu_knowledge(query)

        if context:
            # Always use the context - don't give generic responses
            # Clean up the context first
            clean_context = re.sub(r'From [^\n]+\(Chunk \d+\):\s*', '', context)
            clean_context = re.sub(r'Page \d+:\s*', '', clean_context)
            
            # Use smart response extractor to answer the specific question
            response = extract_answer_from_context(query, clean_context)

            # Add relevant KLU information with proper formatting
            if klu_info:
                response += "\n🎓 **KLU Information:**\n\n"
                for category, info in klu_info.items():
                    # Add category header with appropriate icon
                    category_name = category.replace('_', ' ').title()
                    if category == 'university_info':
                        response += f"🏛️ **{category_name}:**\n"
                    elif category == 'courses':
                        response += f"📚 **{category_name}:**\n"
                    elif category == 'admissions':
                        response += f"📝 **{category_name}:**\n"
                    elif category == 'facilities':
                        response += f"🏗️ **{category_name}:**\n"
                    elif category == 'placements':
                        response += f"💼 **{category_name}:**\n"
                    elif category == 'research':
                        response += f"🔬 **{category_name}:**\n"
                    else:
                        response += f"📋 **{category_name}:**\n"
                    
                    if isinstance(info, dict):
                        for key, value in info.items():
                            key_name = key.replace('_', ' ').title()
                            # Add appropriate icons for specific fields
                            if 'name' in key.lower():
                                response += f"  🏫 {key_name}: {value}\n"
                            elif 'location' in key.lower():
                                response += f"  📍 {key_name}: {value}\n"
                            elif 'established' in key.lower():
                                response += f"  📅 {key_name}: {value}\n"
                            elif 'type' in key.lower():
                                response += f"  🎓 {key_name}: {value}\n"
                            elif 'accreditation' in key.lower():
                                response += f"  ⭐ {key_name}: {value}\n"
                            elif 'package' in key.lower():
                                response += f"  💰 {key_name}: {value}\n"
                            elif 'companies' in key.lower():
                                response += f"  🏢 {key_name}: {value}\n"
                            elif 'training' in key.lower():
                                response += f"  📖 {key_name}: {value}\n"
                            else:
                                response += f"  • {key_name}: {value}\n"
                    elif isinstance(info, list):
                        for item in info:
                            response += f"  • {item}\n"
                    else:
                        response += f"  • {info}\n"
                    response += "\n"
        else:
            # No context from documents, use only KLU knowledge
            if klu_info:
                response = f"🎓 **Here's information about KLU related to your query:**\n\n"
                for category, info in klu_info.items():
                    # Add category header with appropriate icon
                    category_name = category.replace('_', ' ').title()
                    if category == 'university_info':
                        response += f"🏛️ **{category_name}:**\n"
                    elif category == 'courses':
                        response += f"📚 **{category_name}:**\n"
                    elif category == 'admissions':
                        response += f"📝 **{category_name}:**\n"
                    elif category == 'facilities':
                        response += f"🏗️ **{category_name}:**\n"
                    elif category == 'placements':
                        response += f"💼 **{category_name}:**\n"
                    elif category == 'research':
                        response += f"🔬 **{category_name}:**\n"
                    else:
                        response += f"📋 **{category_name}:**\n"
                    
                    if isinstance(info, dict):
                        for key, value in info.items():
                            key_name = key.replace('_', ' ').title()
                            # Add appropriate icons for specific fields
                            if 'name' in key.lower():
                                response += f"  🏫 {key_name}: {value}\n"
                            elif 'location' in key.lower():
                                response += f"  📍 {key_name}: {value}\n"
                            elif 'established' in key.lower():
                                response += f"  📅 {key_name}: {value}\n"
                            elif 'type' in key.lower():
                                response += f"  🎓 {key_name}: {value}\n"
                            elif 'accreditation' in key.lower():
                                response += f"  ⭐ {key_name}: {value}\n"
                            elif 'package' in key.lower():
                                response += f"  💰 {key_name}: {value}\n"
                            elif 'companies' in key.lower():
                                response += f"  🏢 {key_name}: {value}\n"
                            elif 'training' in key.lower():
                                response += f"  📖 {key_name}: {value}\n"
                            else:
                                response += f"  • {key_name}: {value}\n"
                    elif isinstance(info, list):
                        for item in info:
                            response += f"  • {item}\n"
                    else:
                        response += f"  • {info}\n"
                    response += "\n"
            else:
                # General response for non-KLU queries
                response = self._generate_general_response(query)

        return response

    def _generate_general_response(self, query: str) -> str:
        """Generate response for general queries"""
        general_responses = {
            "hello": "Hello! I'm the KLU AI Chatbot. I can help you with information about Koneru Lakshmaiah University, analyze your documents, or answer general questions. How can I assist you today?",
            "hi": "Hi there! I'm here to help you with KLU-related information, document analysis, and general queries. What would you like to know?",
            "how are you": "I'm functioning well, thank you for asking! Ready to help you with information about KLU or your documents.",
            "thank you": "You're welcome! Feel free to ask if you need any more information or assistance.",
            "what can you do": """I can help you with:

• **KLU Information**: Courses, admissions, placements, facilities, research
• **Document Analysis**: Upload and analyze PDF, Word, Excel, Text files
• **Q&A**: Answer questions based on your uploaded documents
• **General Knowledge**: Provide information on various topics

You can drag and drop files into the chat or use the file explorer to upload documents.""",
            "help": """Here's how you can use me:

1. **Ask about KLU**: Questions about courses, admissions, placements, etc.
2. **Upload documents**: Drag & drop files or use the upload button
3. **Ask about documents**: Once uploaded, ask questions about your files
4. **General questions**: I can help with various topics

Try asking: 'What courses does KLU offer?' or upload a document and ask questions about it!"""
        }

        query_lower = query.lower()
        for key, response in general_responses.items():
            if key in query_lower:
                return response

        # If no context and no KLU info, but documents exist, suggest being specific
        return f"I found your uploaded documents but need a more specific question to search them effectively.\n\n**Try asking:**\n• What are the main topics in the document?\n• Summarize the key points\n• What is [specific topic] about?\n• List the important information\n\nOr ask about KLU: courses, admissions, placements, facilities, etc."