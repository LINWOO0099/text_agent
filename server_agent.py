#!/usr/bin/env python3
"""
Text Agent - Flask API Server Version
RESTful API for remote command execution with Voice support
"""

import datetime
import re
import logging
from functools import wraps
from flask import Flask, request, jsonify, Response
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for web clients

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per hour"],
    storage_uri="memory://"
)

# Initialize voice agent
try:
    from voice_agent import VoiceAgent
    voice_agent = VoiceAgent()
    VOICE_AVAILABLE = True
except ImportError:
    voice_agent = None
    VOICE_AVAILABLE = False
    logger.warning("Voice agent not available. Install requirements-voice.txt for voice features.")


class ServerAgent:
    """Server-side agent for API command processing."""
    
    def __init__(self):
        self.commands_help = {
            'time': 'Get current time',
            'date': 'Get current date',
            'day': 'Get current day of week',
            'hello': 'Greet the agent',
            'help': 'Show available commands',
            'search <query>': 'Search for something',
            'open <site>': 'Open a website (google, youtube, github)',
            'status': 'Check agent health',
        }
    
    def sanitize_command(self, command: str) -> str:
        """Sanitize input to prevent injection attacks."""
        return re.sub(r'[^\w\s\-\.\?\/\@\#]', '', command.strip())
    
    def process_command(self, command: str) -> dict:
        """Process a command and return response."""
        command = self.sanitize_command(command).lower()
        
        logger.info(f"Processing command: {command}")
        
        try:
            if 'time' in command:
                response = datetime.datetime.now().strftime("%I:%M %p")
                return {"success": True, "response": f"⏰ Current time: {response}"}
            
            elif 'date' in command:
                response = datetime.datetime.now().strftime("%B %d, %Y")
                return {"success": True, "response": f"📅 Date: {response}"}
            
            elif 'day' in command:
                response = datetime.datetime.now().strftime("%A")
                return {"success": True, "response": f"📆 Day: {response}"}
            
            elif any(g in command for g in ['hello', 'hi', 'hey']):
                return {"success": True, "response": "👋 Hello! How can I help you today?"}
            
            elif 'help' in command:
                help_text = "\n".join([f"  • {cmd}: {desc}" for cmd, desc in self.commands_help.items()])
                return {"success": True, "response": f"📋 Available commands:\n{help_text}"}
            
            elif 'search' in command:
                query = command.replace('search', '').strip()
                if query:
                    return {"success": True, "response": f"🔍 Would search for: '{query}'"}
                else:
                    return {"success": False, "response": "Please specify what to search for."}
            
            elif 'open' in command:
                site = command.replace('open', '').strip()
                sites = {
                    'google': 'https://google.com',
                    'youtube': 'https://youtube.com',
                    'github': 'https://github.com',
                    'twitter': 'https://twitter.com',
                    'reddit': 'https://reddit.com',
                }
                if site in sites:
                    return {"success": True, "response": f"🌐 Would open: {sites[site]}"}
                else:
                    return {"success": False, "response": f"Unknown site: {site}. Available: {', '.join(sites.keys())}"}
            
            elif any(x in command for x in ['exit', 'quit', 'bye']):
                return {"success": True, "response": "👋 Goodbye! (Session ended)"}
            
            elif 'status' in command or 'health' in command:
                return {"success": True, "response": "✅ Agent is running normally."}
            
            else:
                return {"success": False, "response": "❓ Command not recognized. Type 'help' for available commands."}
        
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return {"success": False, "response": f"⚠️ Error: {str(e)}"}


# Initialize agent
agent = ServerAgent()


def api_response(success: bool, response: str, status_code: int = 200):
    """Standardized API response format."""
    return jsonify({
        "success": success,
        "response": response,
        "timestamp": datetime.datetime.now().isoformat()
    }), status_code


@app.route('/api/command', methods=['POST'])
@limiter.limit("10 per minute")
def handle_command():
    """Handle incoming command via POST request."""
    try:
        data = request.get_json()
        if not data:
            return api_response(False, "Invalid JSON payload", 400)
        
        command = data.get('command', '')
        if not command:
            return api_response(False, "Missing 'command' field", 400)
        
        result = agent.process_command(command)
        return api_response(result['success'], result['response'])
    
    except Exception as e:
        logger.error(f"Error in handle_command: {e}")
        return api_response(False, f"Server error: {str(e)}", 500)


@app.route('/api/command/<command>', methods=['GET'])
@limiter.limit("10 per minute")
def handle_command_get(command):
    """Handle incoming command via GET request (URL encoded)."""
    result = agent.process_command(command)
    return api_response(result['success'], result['response'])


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "agent": "ready",
        "version": "1.0.0",
        "timestamp": datetime.datetime.now().isoformat()
    })


@app.route('/api/help', methods=['GET'])
def api_help():
    """Return available commands."""
    help_text = {cmd: desc for cmd, desc in agent.commands_help.items()}
    return jsonify({
        "commands": help_text,
        "usage": {
            "post": "POST /api/command with {\"command\": \"your command\"}",
            "get": "GET /api/command/<command>"
        }
    })


# ==================== Voice Endpoints ====================

@app.route('/api/voice/speak', methods=['POST'])
@limiter.limit("20 per minute")
def voice_speak():
    """Convert text to speech audio (returns MP3)."""
    if not VOICE_AVAILABLE:
        return jsonify({"error": "Voice features not available. Install requirements-voice.txt"}), 503
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON payload"}), 400
        
        text = data.get('text', '')
        language = data.get('language', 'en')
        
        if not text:
            return jsonify({"error": "Missing 'text' field"}), 400
        
        success, result = voice_agent.text_to_speech(text, language)
        
        if success:
            return Response(result, mimetype='audio/mpeg')
        else:
            return jsonify({"error": result}), 500
            
    except Exception as e:
        logger.error(f"Error in voice_speak: {e}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500


@app.route('/api/voice/speak.json', methods=['POST'])
@limiter.limit("20 per minute")
def voice_speak_json():
    """Convert text to speech (returns JSON with base64 audio)."""
    if not VOICE_AVAILABLE:
        return jsonify({"error": "Voice features not available. Install requirements-voice.txt"}), 503
    
    try:
        import base64
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON payload"}), 400
        
        text = data.get('text', '')
        language = data.get('language', 'en')
        
        if not text:
            return jsonify({"error": "Missing 'text' field"}), 400
        
        success, result = voice_agent.text_to_speech(text, language)
        
        if success:
            audio_base64 = base64.b64encode(result).decode('utf-8')
            return jsonify({
                "success": True,
                "audio": audio_base64,
                "format": "mp3",
                "text": text
            })
        else:
            return jsonify({"success": False, "error": result}), 500
            
    except Exception as e:
        logger.error(f"Error in voice_speak_json: {e}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500


@app.route('/api/voice/transcribe', methods=['POST'])
@limiter.limit("10 per minute")
def voice_transcribe():
    """Transcribe speech audio to text."""
    if not VOICE_AVAILABLE:
        return jsonify({"error": "Voice features not available. Install requirements-voice.txt"}), 503
    
    try:
        if 'audio' not in request.files:
            return jsonify({"error": "No audio file provided"}), 400
        
        audio_file = request.files['audio']
        language = request.form.get('language', 'en-US')
        
        audio_bytes = audio_file.read()
        success, result = voice_agent.speech_to_text(audio_bytes, language)
        
        if success:
            return jsonify({
                "success": True,
                "text": result,
                "language": language
            })
        else:
            return jsonify({"success": False, "error": result}), 400
            
    except Exception as e:
        logger.error(f"Error in voice_transcribe: {e}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500


@app.route('/api/voice/languages', methods=['GET'])
def voice_languages():
    """Get supported languages for text-to-speech."""
    if not VOICE_AVAILABLE:
        return jsonify({"error": "Voice features not available"}), 503
    
    languages = voice_agent.get_supported_languages()
    return jsonify({
        "languages": languages,
        "default": "en"
    })


@app.route('/', methods=['GET'])
def index():
    """Root endpoint with basic info."""
    voice_status = "✅ Voice enabled" if VOICE_AVAILABLE else "❌ Voice disabled (install requirements-voice.txt)"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Text Agent API</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 50px auto; padding: 20px; }}
            h1 {{ color: #333; }}
            .endpoint {{ background: #f4f4f4; padding: 10px; margin: 10px 0; border-radius: 5px; }}
            code {{ background: #e0e0e0; padding: 2px 6px; border-radius: 3px; }}
            .voice {{ background: #e8f5e9; }}
            .status {{ color: #4caf50; font-weight: bold; }}
        </style>
    </head>
    <body>
        <h1>🤖 Text Agent API Server</h1>
        <p class="status">{voice_status}</p>
        <p>The agent is running and ready to accept commands!</p>

        <h2>Command Endpoints</h2>
        <div class="endpoint">
            <strong>Health Check:</strong> <code>GET /health</code>
        </div>
        <div class="endpoint">
            <strong>Send Command (POST):</strong> <code>POST /api/command</code>
        </div>
        <div class="endpoint">
            <strong>Send Command (GET):</strong> <code>GET /api/command/your%20command</code>
        </div>
        <div class="endpoint">
            <strong>Help:</strong> <code>GET /api/help</code>
        </div>

        <h2>🎤 Voice Endpoints</h2>
        <div class="endpoint voice">
            <strong>Text-to-Speech (MP3):</strong> <code>POST /api/voice/speak</code>
        </div>
        <div class="endpoint voice">
            <strong>Text-to-Speech (Base64):</strong> <code>POST /api/voice/speak.json</code>
        </div>
        <div class="endpoint voice">
            <strong>Speech-to-Text:</strong> <code>POST /api/voice/transcribe</code>
        </div>
        <div class="endpoint voice">
            <strong>Supported Languages:</strong> <code>GET /api/voice/languages</code>
        </div>

        <h2>Example (curl)</h2>
        <h3>Send Command</h3>
        <pre><code>curl -X POST http://localhost:5000/api/command \\
  -H "Content-Type: application/json" \\
  -d '{{"command": "what time is it"}}'</code></pre>

        <h3>Text-to-Speech</h3>
        <pre><code>curl -X POST http://localhost:5000/api/voice/speak \\
  -H "Content-Type: application/json" \\
  -d '{{"text": "Hello! I am your voice agent."}}' \\
  --output speech.mp3</code></pre>

        <h3>Speech-to-Text</h3>
        <pre><code>curl -X POST http://localhost:5000/api/voice/transcribe \\
  -F "audio=@recording.wav" \\
  -F "language=en-US"</code></pre>
    </body>
    </html>
    """


@app.errorhandler(429)
def ratelimit_handler(e):
    """Handle rate limit exceeded."""
    return api_response(False, "Rate limit exceeded. Please slow down.", 429)


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return api_response(False, "Endpoint not found", 404)


if __name__ == '__main__':
    import os
    
    # Get configuration from environment
    host = os.getenv('AGENT_HOST', '0.0.0.0')
    port = int(os.getenv('AGENT_PORT', '5000'))
    debug = os.getenv('AGENT_DEBUG', 'false').lower() == 'true'
    
    logger.info(f"Starting server on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
