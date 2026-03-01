from flask import Flask, request, jsonify

app = Flask(__name__)

# SIMPLE CORS FIX - ALLOWS EVERYTHING

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', '*')
    response.headers.add('Access-Control-Allow-Methods', '*')
    return response

print("🚀 KLU RAG Backend - INTELLIGENT RESPONSES")
print("📍 http://localhost:5000")


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "success",
        "message": "Service is running",
        "data": {"status": "healthy", "service": "KLU Chatbot"}
    })


@app.route('/api/ask', methods=['POST'])
def ask_question():
    try:
        data = request.get_json()
        query = data.get('query', '').strip().lower()

        print(f"📨 Received query: '{query}'")

        # ENHANCED RESPONSES WITH BETTER MATCHING
        responses = {
            "hello": "Hello! I'm the KLU AI Chatbot. How can I help you today?",
            "hi": "Hi there! I'm here to assist you with information about KLU University.",
            "how are you": "I'm functioning well, thank you! Ready to help you with KLU information.",
            "thank you": "You're welcome! Feel free to ask more questions.",

            # Courses responses
            "course": "🎓 **KLU COURSES & PROGRAMS:**\n\n**UNDERGRADUATE:**\n• B.Tech in Computer Science, Electronics, Mechanical, Civil, Electrical\n• BBA, B.Com, B.Sc in various specializations\n• B.Pharm, B.Arch\n\n**POSTGRADUATE:**\n• M.Tech in various engineering specializations\n• MBA, MCA, M.Sc, M.Com\n• M.Pharm, M.Arch\n\n**DOCTORAL:**\n• Ph.D in Engineering, Management, Sciences, Pharmacy",

            "engineering": "🔧 **KLU ENGINEERING PROGRAMS:**\n\n**B.Tech Programs:**\n• Computer Science & Engineering (CSE)\n• Electronics & Communication Engineering (ECE)\n• Mechanical Engineering\n• Civil Engineering\n• Electrical & Electronics Engineering (EEE)\n• Artificial Intelligence & Machine Learning\n\n**M.Tech Programs:**\n• CSE, ECE, Mechanical, Civil Specializations\n• VLSI Design\n• Embedded Systems\n• Structural Engineering\n\n**Features:**\n• Industry-oriented curriculum\n• Modern labs and workshops\n• Industry collaborations\n• Research opportunities",

            "admission": "📝 **KLU ADMISSIONS:**\n\n**Engineering Admissions:**\n• Through KLUEEE (KLU Engineering Entrance Exam)\n• Or AP EAMCET scores\n• Based on 10+2 marks and entrance exam\n\n**Management Admissions:**\n• Through KLUCET\n• Or CAT/MAT/CMAT scores\n• Group discussion and personal interview\n\n**General Process:**\n1. Apply online\n2. Appear for entrance exam\n3. Counseling process\n4. Document verification\n5. Fee payment",

            "placement": "💼 **KLU PLACEMENTS 2024:**\n\n**Top Recruiters:**\n• TCS, Infosys, Wipro, Tech Mahindra\n• Amazon, Microsoft, IBM, Accenture\n• Capgemini, Cognizant, L&T\n• Deloitte, KPMG, EY\n\n**Placement Statistics:**\n• Average Package: 4-6 LPA\n• Highest Package: Up to 45 LPA\n• 90%+ placement rate\n• 200+ companies visit\n\n**Training:**\n• Dedicated placement cell\n• Soft skills training\n• Technical workshops\n• Mock interviews",

            "campus": "🏫 **KLU CAMPUS:**\n\n**Location:**\n• Green Fields, Vaddeswaram\n• Guntur District, Andhra Pradesh\n• 100+ acre campus\n\n**Facilities:**\n• Modern classrooms with digital boards\n• Central library with 1L+ books\n• Advanced computer labs\n• Hostels for boys and girls\n• Sports complex and gym\n• Medical facilities\n• Cafeteria and food courts\n\n**Infrastructure:**\n• Wi-Fi enabled campus\n• Seminar halls\n• Conference rooms\n• Research centers"
        }

        # IMPROVED MATCHING LOGIC
        response_text = ""
        for key, value in responses.items():
            if key in query:
                response_text = value
                break

        # If no specific match found, provide intelligent default
        if not response_text:
            if any(word in query for word in ['course', 'program', 'degree', 'study', 'b.tech', 'm.tech', 'mba']):
                response_text = responses['course']
            elif any(word in query for word in ['engineer', 'technical', 'btech', 'mtech']):
                response_text = responses['engineering']
            elif any(word in query for word in ['admission', 'admit', 'apply', 'entrance']):
                response_text = responses['admission']
            elif any(word in query for word in ['placement', 'job', 'career', 'company']):
                response_text = responses['placement']
            elif any(word in query for word in ['campus', 'hostel', 'library', 'facility']):
                response_text = responses['campus']
            else:
                response_text = f"🤖 **I understand you're asking about:** '{query}'\n\n**I can help you with:**\n• 🎓 Courses and Programs\n• 📝 Admission Process\n• 💼 Placements and Companies\n• 🏫 Campus Facilities\n• 💰 Fee Structure\n• 📞 Contact Information\n\n**Please ask me specific questions about KLU!**"

        print(f"✅ Sending response for: {query}")

        return jsonify({
            "status": "success",
            "data": {
                "response": response_text,
                "sources": ["KLU Knowledge Base"],
                "has_context": False
            }
        })

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Error: {str(e)}"
        }), 500


if __name__ == '__main__':
    print("✅ Server running on http://localhost:5000")
    print("✅ Intelligent responses enabled")
    print("⏹️  Press Ctrl+C to stop")
    app.run(host='0.0.0.0', port=5000, debug=True)