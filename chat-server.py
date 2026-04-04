#!/usr/bin/env python3
import json
import subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

PORT = 3000
current_session_id = None

class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_file('chat-ui.html', 'text/html')
        elif self.path == '/chat-ui.html':
            self.serve_file('chat-ui.html', 'text/html')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == '/api/chat':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))
            message = data.get('message', '')
            
            if not message:
                self.send_json({'error': 'Message required'}, 400)
                return

            reply = self.run_openclaw_agent(message)
            self.send_json({'reply': reply})
        else:
            self.send_error(404)

    def serve_file(self, filename, content_type):
        path = Path(__file__).parent / filename
        if not path.exists():
            self.send_error(404)
            return
        content = path.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', f'{content_type}; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, data, status=200):
        content = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def run_openclaw_agent(self, message):
        global current_session_id
        
        args = ['openclaw', 'agent', '--message', message]
        if current_session_id:
            args.extend(['--session-id', current_session_id])
        args.append('--json')

        print('Running:', ' '.join(args))
        
        try:
            result = subprocess.run(
                args,
                capture_output=True,
                text=True,
                cwd=str(Path(__file__).parent)
            )
            
            print('Exit code:', result.returncode)
            print('Stderr:', result.stderr)
            
            try:
                data = json.loads(result.stdout)
                if data.get('sessionId'):
                    current_session_id = data['sessionId']
                return data.get('reply') or data.get('text') or 'No reply'
            except json.JSONDecodeError:
                return result.stdout or result.stderr or 'Error'
                
        except Exception as e:
            return f'Error: {str(e)}'

    def log_message(self, format, *args):
        pass

def main():
    server = HTTPServer(('127.0.0.1', PORT), ChatHandler)
    print(f'Chat server running at http://localhost:{PORT}')
    print(f'Open http://localhost:{PORT}/chat-ui.html in your browser')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nShutting down...')
        server.server_close()

if __name__ == '__main__':
    main()
