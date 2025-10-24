import os
import sys

# Add the parent directory to Python path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, send_file

def create_app():
    app = Flask(__name__)
    
    # Load configuration - FIXED IMPORT
    from app.config import get_config
    app.config.from_object(get_config())
    
    # Import services here (after app creation to avoid circular imports)
    from services.file_handler import FileHandler
    from services.text_extractor import TextExtractor
    from services.regex_detector import RegexDetector
    from services.redaction_engine import RedactionEngine
    from services.logger import RedactionLogger
    
    # Initialize services
    file_handler = FileHandler()
    text_extractor = TextExtractor()
    detector = RegexDetector()
    redaction_engine = RedactionEngine()
    logger = RedactionLogger(app.config['LOG_FILE'])
    
    # Ensure upload directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['REDACTED_FOLDER'], exist_ok=True)
    
    @app.route('/')
    def home():
        return jsonify({
            "message": "Smart AI File Redaction Tool API",
            "version": "1.0",
            "supported_formats": ["pdf", "png", "jpg", "jpeg"]
        })
    
    @app.route('/upload', methods=['POST'])
    def upload_file():
        """Handle file upload and initial processing"""
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        success, message, filepath = file_handler.save_uploaded_file(file)
        
        if not success:
            return jsonify({"error": message}), 400
        
        file_type = file_handler.get_file_type(file.filename)
        
        # Extract text
        success, extracted_text = text_extractor.extract_text(filepath, file_type)
        if not success:
            return jsonify({"error": extracted_text}), 500
        
        # Detect sensitive information
        findings = detector.detect_sensitive_data(extracted_text)
        
        response_data = {
            "filename": file.filename,
            "file_type": file_type,
            "filepath": filepath,
            "extracted_text": extracted_text,
            "findings": findings,
            "text_length": len(extracted_text),
            "findings_count": len(findings)
        }
        
        return jsonify(response_data)
    
    @app.route('/redact', methods=['POST'])
    def redact_document():
        """Apply redactions and generate output"""
        data = request.json
        filename = data.get('filename')
        filepath = data.get('filepath')
        file_type = data.get('file_type')
        findings = data.get('findings', [])
        user_actions = data.get('user_actions', [])
        
        # Apply user actions to findings
        filtered_findings = []
        for finding in findings:
            user_decision = next(
                (ua for ua in user_actions if ua.get('text') == finding['text']), 
                None
            )
            if not user_decision or user_decision.get('action') != 'ignore':
                filtered_findings.append(finding)
        
        # Generate output filename
        output_filename = file_handler.generate_output_filename(filename)
        output_path = os.path.join(app.config['REDACTED_FOLDER'], output_filename)
        
        # Apply redactions based on file type
        success = False
        if file_type == 'pdf':
            success = redaction_engine.create_redacted_pdf(filepath, filtered_findings, output_path)
        elif file_type == 'images':
            success = redaction_engine.create_redacted_image(filepath, filtered_findings, output_path)
        
        if success:
            # Log the redaction
            logger.log_redaction(filename, filtered_findings, user_actions)
            
            return jsonify({
                "success": True,
                "redacted_file": output_filename,
                "redactions_applied": len(filtered_findings),
                "download_url": f"/download/{output_filename}"
            })
        else:
            return jsonify({"error": "Redaction failed"}), 500
    
    @app.route('/download/<filename>')
    def download_file(filename):
        """Download redacted file"""
        filepath = os.path.join(app.config['REDACTED_FOLDER'], filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({"error": "File not found"}), 404
    
    @app.route('/logs')
    def get_logs():
        """Get redaction logs"""
        limit = request.args.get('limit', 50, type=int)
        logs = logger.get_recent_logs(limit)
        return jsonify({"logs": logs})
    
    return app

# For direct execution
if __name__ == '__main__':
    app = create_app()
    print("🚀 Smart AI File Redaction Tool starting...")
    print("🌐 Server running on: http://localhost:5000")
    print("📁 Upload folder:", app.config['UPLOAD_FOLDER'])
    print("📁 Redacted folder:", app.config['REDACTED_FOLDER'])
    app.run(debug=True, port=5000)