#!/usr/bin/env python3
"""
Text Agent - AWS Lambda Version
Serverless deployment for AWS Lambda
"""

import json
import datetime
import re
import logging
from typing import Any, Dict

# Configure logging for CloudWatch
logger = logging.getLogger()
logger.setLevel(logging.INFO)


class LambdaAgent:
    """Serverless agent for AWS Lambda."""
    
    def __init__(self):
        self.commands_help = {
            'time': 'Get current time',
            'date': 'Get current date',
            'day': 'Get current day of week',
            'hello': 'Greet the agent',
            'help': 'Show available commands',
            'search <query>': 'Search for something',
            'status': 'Check agent health',
        }
    
    def sanitize_command(self, command: str) -> str:
        """Sanitize input to prevent injection attacks."""
        return re.sub(r'[^\w\s\-\.\?\/\@\#]', '', command.strip())
    
    def process_command(self, command: str) -> Dict[str, Any]:
        """Process a command and return response."""
        command = self.sanitize_command(command).lower()
        
        logger.info(f"Processing command: {command}")
        
        try:
            if 'time' in command:
                # Use UTC time for Lambda
                response = datetime.datetime.utcnow().strftime("%I:%M %p UTC")
                return {"success": True, "response": f"⏰ Current time: {response}"}
            
            elif 'date' in command:
                response = datetime.datetime.utcnow().strftime("%B %d, %Y")
                return {"success": True, "response": f"📅 Date: {response}"}
            
            elif 'day' in command:
                response = datetime.datetime.utcnow().strftime("%A")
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
            
            elif 'status' in command or 'health' in command:
                return {"success": True, "response": "✅ Lambda agent is running normally."}
            
            elif any(x in command for x in ['exit', 'quit', 'bye']):
                return {"success": True, "response": "👋 Goodbye! (Lambda session ended)"}
            
            else:
                return {"success": False, "response": "❓ Command not recognized. Type 'help' for available commands."}
        
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return {"success": False, "response": f"⚠️ Error: {str(e)}"}


# Initialize agent (outside handler for potential reuse in warm containers)
agent = LambdaAgent()


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler function.
    
    Event format (API Gateway):
    {
        "resource": "/api/command",
        "path": "/api/command",
        "httpMethod": "POST",
        "headers": { "Content-Type": "application/json" },
        "body": "{\"command\": \"what time is it\"}"
    }
    
    Or direct invocation:
    {
        "command": "what time is it"
    }
    """
    logger.info(f"Received event: {json.dumps(event)}")
    
    try:
        # Extract command from event
        command = None
        
        # API Gateway proxy integration
        if 'httpMethod' in event:
            if event['httpMethod'] == 'POST' and event.get('body'):
                body = json.loads(event['body'])
                command = body.get('command', '')
            elif event['httpMethod'] == 'GET' and event.get('pathParameters'):
                command = event['pathParameters'].get('command', '')
        
        # Direct Lambda invocation
        elif 'command' in event:
            command = event['command']
        
        if not command:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'success': False,
                    'response': "Missing 'command' in request",
                    'timestamp': datetime.datetime.utcnow().isoformat()
                })
            }
        
        # Process the command
        result = agent.process_command(command)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': result['success'],
                'response': result['response'],
                'timestamp': datetime.datetime.utcnow().isoformat()
            })
        }
    
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': False,
                'response': "Invalid JSON in request body",
                'timestamp': datetime.datetime.utcnow().isoformat()
            })
        }
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': False,
                'response': f"Server error: {str(e)}",
                'timestamp': datetime.datetime.utcnow().isoformat()
            })
        }
