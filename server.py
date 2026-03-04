import http.server
import socketserver
import urllib.parse
import sqlite3
import uuid
import re
from lxml import etree
import templates

PORT = 8080
DB_FILE = 'cms.db'

# Simple in-memory session store
sessions = {}

def complex_xss_filter(text):
    # This filter looks complex but is bypassable.
    # It removes <script> and common event handlers using regex.
    blacklist = [
        r'<script.*?>.*?</script>',
        r'on\w+\s*=',
        r'javascript:',
        r'<iframe.*?>',
        r'<object.*?>'
    ]
    for pattern in blacklist:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
    return text

class VulnerableCMSHandler(http.server.BaseHTTPRequestHandler):
    def get_db_connection(self):
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn

    def get_current_user(self):
        cookie = self.headers.get('Cookie')
        if cookie:
            for c in cookie.split(';'):
                if 'session_id=' in c:
                    session_id = c.strip().split('=')[1]
                    return sessions.get(session_id)
        return None

    def redirect(self, path):
        self.send_response(303)
        self.send_header('Location', path)
        self.end_headers()

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        params = urllib.parse.parse_qs(parsed_path.query)
        user = self.get_current_user()

        if path == '/login':
            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.login_page().encode())

        elif path == '/logout':
            cookie = self.headers.get('Cookie')
            if cookie:
                for c in cookie.split(';'):
                    if 'session_id=' in c:
                        session_id = c.strip().split('=')[1]
                        if session_id in sessions:
                            del sessions[session_id]
            self.send_response(303)
            self.send_header('Location', '/')
            self.send_header('Set-Cookie', 'session_id=; Max-Age=0')
            self.end_headers()

        elif path == '/':
            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.home_page(user).encode())

        elif path == '/dashboard':
            if not user:
                return self.redirect('/login')
            
            conn = self.get_db_connection()
            posts = conn.execute('SELECT * FROM posts WHERE author_id = ?', (user['id'],)).fetchall()
            conn.close()
            
            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.dashboard_page(user, posts).encode())

        elif path == '/admin':
            if not user:
                return self.redirect('/login')
            
            # VULNERABILITY: Vertical BAC (Broken Access Control)
            # Only checking if logged in, NOT checking for 'admin' role.
            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.admin_page(user).encode())

        elif path == '/post':
            if not user:
                return self.redirect('/login')
            
            post_id = params.get('id', [None])[0]
            if not post_id:
                return self.redirect('/dashboard')
            
            conn = self.get_db_connection()
            # VULNERABILITY: Horizontal BAC (Broken Access Control)
            # Fetching post by ID without checking if it belongs to current user.
            post = conn.execute('SELECT * FROM posts WHERE id = ?', (post_id,)).fetchone()
            conn.close()
            
            if not post:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Post not found")
                return

            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.post_page(user, post).encode())

        elif path == '/vulnerabilities':
            if not user:
                return self.redirect('/login')
            
            # VULNERABILITY: Cross-Site Scripting (XSS) with "Complex" Filter
            raw_search_query = params.get('search', [""])[0]
            search_query = complex_xss_filter(raw_search_query)
            
            # VULNERABILITY: SQL Injection (SQLi)
            sql_query_input = params.get('query', [None])[0]
            query_results = []
            if sql_query_input:
                conn = self.get_db_connection()
                try:
                    # Extremely unsafe string formatting for SQLi
                    unsafe_sql = f"SELECT id, username, role FROM users WHERE username = '{sql_query_input}'"
                    query_results = conn.execute(unsafe_sql).fetchall()
                except Exception as e:
                    query_results = [[f"Error: {str(e)}"]]
                conn.close()

            self.send_response(200)
            self.end_headers()
            # Passing search_query directly to template for XSS
            self.wfile.write(templates.security_labs_page(user, search_query, query_results).encode())

        elif path == '/debug':
            if not user:
                return self.redirect('/login')
            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.debug_page(user).encode())

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found")

    def do_POST(self):
        if self.path == '/login':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)
            
            username = params.get('username', [""])[0]
            password = params.get('password', [""])[0]
            
            conn = self.get_db_connection()
            user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
            conn.close()
            
            if user:
                session_id = str(uuid.uuid4())
                sessions[session_id] = dict(user)
                self.send_response(303)
                self.send_header('Location', '/dashboard')
                self.send_header('Set-Cookie', f'session_id={session_id}; HttpOnly; Path=/')
                self.end_headers()
            else:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(templates.login_page("Invalid credentials").encode())

        elif self.path == '/debug/ssti':
            user = self.get_current_user()
            if not user: return self.redirect('/login')
            
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)
            template_str = params.get('template', [""])[0]
            
            # VULNERABILITY: SSTI (Server-Side Template Injection)
            # Using eval() on user input to "render" a template.
            try:
                # We "render" the template by treating it as an f-string
                rendered = eval(f'f"{template_str}"')
            except Exception as e:
                rendered = f"Error: {str(e)}"
            
            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.debug_result_page(user, "Template Render Result", rendered).encode())

        elif self.path == '/debug/xxe':
            user = self.get_current_user()
            if not user: return self.redirect('/login')
            
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)
            xml_data = params.get('xml', [""])[0]
            
            # VULNERABILITY: XXE (XML External Entity)
            # Parsing XML with resolve_entities=True (vulnerable in lxml)
            try:
                parser = etree.XMLParser(resolve_entities=True, no_network=False)
                root = etree.fromstring(xml_data.encode(), parser)
                result = etree.tostring(root).decode()
            except Exception as e:
                result = f"Error: {str(e)}"
            
            self.send_response(200)
            self.end_headers()
            self.wfile.write(templates.debug_result_page(user, "XML Parsing Result", result).encode())

if __name__ == '__main__':
    with socketserver.TCPServer(("0.0.0.0", PORT), VulnerableCMSHandler) as httpd:
        print(f"Server started at http://0.0.0.0:{PORT}")
        httpd.serve_forever()
