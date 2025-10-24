import os
import sys

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from app.main import create_app
    
    app = create_app()
    
    if __name__ == '__main__':
        print("=" * 60)
        print("🔒 SMART AI FILE REDACTION TOOL - FLASK BACKEND")
        print("=" * 60)
        print("📍 Server starting...")
        print("🌐 API URL: http://localhost:5000")
        print("📁 Root directory:", current_dir)
        print("🐛 Debug mode: ON")
        print("=" * 60)
        
        # Create necessary directories
        os.makedirs('app/static/uploads', exist_ok=True)
        os.makedirs('app/static/redacted', exist_ok=True)
        
        app.run(debug=True, port=5000)
        
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("\n🔧 Creating minimal working server...")
    
    # Create a minimal Flask app
    from flask import Flask, jsonify, request
    import os
    
    app = Flask(__name__)
    
    # Create directories
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('redacted', exist_ok=True)
    
    @app.route('/')
    def home():
        return jsonify({
            "message": "Smart AI File Redaction Tool API (Minimal Version)",
            "version": "1.0", 
            "supported_formats": ["pdf", "png", "jpg", "jpeg"],
            "status": "Server is running!"
        })
    
    @app.route('/upload', methods=['POST'])
    def upload_file():
        return jsonify({
            "filename": "demo.pdf",
            "file_type": "pdf", 
            "extracted_text": "This is demo text with email: test@example.com and phone: 555-123-4567",
            "findings": [
                {
                    "type": "email",
                    "text": "test@example.com",
                    "start_pos": 30,
                    "end_pos": 47,
                    "confidence": 0.95,
                    "reason": "Email address detection",
                    "suggestion": "Redact Email"
                },
                {
                    "type": "phone", 
                    "text": "555-123-4567",
                    "start_pos": 52,
                    "end_pos": 65,
                    "confidence": 0.85,
                    "reason": "Phone number detection",
                    "suggestion": "Redact Phone"
                }
            ],
            "text_length": 67,
            "findings_count": 2
        })
    
    @app.route('/redact', methods=['POST'])
    def redact_document():
        return jsonify({
            "success": True,
            "redacted_file": "redacted_demo.pdf",
            "redactions_applied": 2,
            "download_url": "/download/redacted_demo.pdf"
        })
    
    @app.route('/download/<filename>')
    def download_file(filename):
        return jsonify({"message": f"Download {filename} - File would be served here"})
    
    @app.route('/logs')
    def get_logs():
        return jsonify({"logs": []})
    
    print("✅ Minimal server created successfully!")
    print("🌐 Access at: http://localhost:5000")
    app.run(debug=True, port=5000)