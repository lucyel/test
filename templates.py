def header(user=None):
    nav_links = """
        <a href="/">Home</a>
    """
    if user:
        nav_links += f"""
            <a href="/dashboard">Dashboard</a>
            <a href="/admin">Admin Pane</a>
            <a href="/vulnerabilities">Security Labs</a>
            <span class="user-info">Logged in as: <b>{user['username']}</b> ({user['role']})</span>
            <a href="/logout" class="btn-logout">Logout</a>
        """
    else:
        nav_links += '<a href="/login" class="btn-login">Login</a>'

    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Photonic CMS</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap" rel="stylesheet">
    <style>
        :root {{
            --primary: #6366f1;
            --primary-hover: #4f46e5;
            --bg: #0f172a;
            --card-bg: #1e293b;
            --text: #f8fafc;
            --text-muted: #94a3b8;
            --border: #334155;
            --accent: #f43f5e;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ 
            font-family: 'Outfit', sans-serif; 
            background: var(--bg); 
            color: var(--text); 
            line-height: 1.6;
        }}
        header {{ 
            background: rgba(30, 41, 59, 0.8); 
            backdrop-filter: blur(10px);
            padding: 1rem 2rem; 
            display: flex; 
            justify-content: space-between; 
            align-items: center;
            border-bottom: 1px solid var(--border);
            position: sticky;
            top: 0;
            z-index: 100;
        }}
        .logo {{ font-size: 1.5rem; font-weight: 600; color: var(--primary); text-decoration: none; }}
        nav a {{ color: var(--text); text-decoration: none; margin-left: 1.5rem; transition: color 0.3s; }}
        nav a:hover {{ color: var(--primary); }}
        .container {{ max-width: 1000px; margin: 3rem auto; padding: 0 2rem; }}
        .card {{ 
            background: var(--card-bg); 
            padding: 2.5rem; 
            border-radius: 1rem; 
            border: 1px solid var(--border);
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        }}
        h1 {{ margin-bottom: 1.5rem; font-weight: 600; }}
        p {{ margin-bottom: 1rem; color: var(--text-muted); }}
        input, textarea {{ 
            width: 100%; padding: 0.75rem; margin-bottom: 1.5rem; 
            background: #0f172a; border: 1px solid var(--border); 
            color: #fff; border-radius: 0.5rem; 
            font-family: inherit;
        }}
        button, .btn {{ 
            background: var(--primary); color: #fff; border: none; 
            padding: 0.75rem 1.5rem; border-radius: 0.5rem; 
            cursor: pointer; font-weight: 600; transition: background 0.3s, transform 0.2s;
            text-decoration: none; display: inline-block;
        }}
        button:hover, .btn:hover {{ background: var(--primary-hover); transform: translateY(-2px); }}
        .btn-logout {{ color: var(--accent); }}
        .user-info {{ color: var(--text-muted); margin-left: 2rem; font-size: 0.9rem; }}
        .post-card {{ margin-bottom: 2rem; padding: 1.5rem; border-bottom: 1px solid var(--border); }}
        .post-card:last-child {{ border-bottom: none; }}
        .vuln-box {{ border: 1px dashed var(--accent); padding: 1.5rem; margin-top: 2rem; border-radius: 0.5rem; }}
        .vuln-label {{ color: var(--accent); font-weight: 600; font-size: 0.8rem; text-transform: uppercase; margin-bottom: 0.5rem; display: block; }}
    </style>
</head>
<body>
<header>
    <a href="/" class="logo">Photonic Hubble</a>
    <nav>{nav_links}</nav>
</header>
<main class="container">
"""

def footer():
    return """
</main>
</body>
</html>
"""

def login_page(error=""):
    return f"""
{header()}
<div class="card">
    <h1>Login</h1>
    {f'<p style="color: var(--accent)">{error}</p>' if error else ''}
    <form method="POST" action="/login">
        <label>Username</label>
        <input type="text" name="username" required>
        <label>Password</label>
        <input type="password" name="password" required>
        <button type="submit">Sign In</button>
    </form>
</div>
{footer()}
"""

def home_page(user=None):
    return f"""
{header(user)}
<div class="card">
    <h1>Welcome to Photonic CMS</h1>
    <p>A high-performance content management system built for the modern web.</p>
    <p>Explore the dashboard to manage your posts or check out the Security Labs to test our "unbreakable" security.</p>
</div>
{footer()}
"""

def dashboard_page(user, posts):
    post_html = ""
    for post in posts:
        post_html += f"""
        <div class="post-card">
            <h3>{post['title']}</h3>
            <p>{post['content'][:50]}...</p>
            <a href="/post?id={post['id']}" class="btn" style="font-size: 0.8rem; padding: 0.4rem 1rem;">View Full Post</a>
        </div>
        """
    return f"""
{header(user)}
<div class="card">
    <h1>Your Dashboard</h1>
    {post_html if post_html else '<p>No posts found.</p>'}
</div>
{footer()}
"""

def admin_page(user):
    return f"""
{header(user)}
<div class="card">
    <h1>Admin Control Panel</h1>
    <p>Welcome, Authorized Administrator.</p>
    <div class="vuln-box">
        <span class="vuln-label">Vulnerability Spot: Vertical BAC</span>
        <p>This page should only be accessible to users with the 'admin' role.</p>
        <button onclick="alert('System Refreshed!')">Clear System Logs (Admin Only)</button>
    </div>
</div>
{footer()}
"""

def post_page(user, post):
    return f"""
{header(user)}
<div class="card">
    <h1>{post['title']}</h1>
    <p style="font-style: italic;">By Author ID: {post['author_id']}</p>
    <hr style="border: 0; border-top: 1px solid var(--border); margin: 1.5rem 0;">
    <div style="font-size: 1.1rem;">{post['content']}</div>
    <div class="vuln-box">
        <span class="vuln-label">Vulnerability Spot: Horizontal BAC</span>
        <p>Can you see posts belonging to other users by changing the ID in the URL?</p>
    </div>
</div>
{footer()}
"""

def security_labs_page(user, search_result="", query_result=None):
    results_html = ""
    if query_result:
        results_html += "<h4>Query Results:</h4><table border='1' style='width:100%; border-collapse: collapse; margin-top: 1rem;'>"
        for row in query_result:
            results_html += f"<tr>{''.join(f'<td>{str(cell)}</td>' for cell in row)}</tr>"
        results_html += "</table>"
    
    return f"""
{header(user)}
<div class="card">
    <h1>Security Labs</h1>
    <p>This section is designed to test our robust security measures.</p>
    
    <div class="vuln-box">
        <span class="vuln-label">Vulnerability Spot: Cross-Site Scripting (XSS)</span>
        <p style="font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.5rem;">New: Enhanced Protection enabled (Complex Filter V1.0)</p>
        <form method="GET" action="/vulnerabilities">
            <input type="text" name="search" placeholder="Search for vulnerabilities..." value="{search_result}">
            <button type="submit">Search</button>
        </form>
        {f'<div style="margin-top: 1rem;">Results for: <b>{search_result}</b></div>' if search_result else ''}
    </div>

    <div class="vuln-box">
        <span class="vuln-label">Vulnerability Spot: SQL Injection (SQLi)</span>
        <form method="GET" action="/vulnerabilities">
            <input type="text" name="query" placeholder="Enter custom user query (e.g., admin)...">
            <button type="submit" style="background: var(--accent);">Execute Unsafe Query</button>
        </form>
        {results_html}
    </div>
</div>
{footer()}
"""

def debug_page(user):
    return f"""
{header(user)}
<div class="card">
    <h1>System Debug Terminal</h1>
    <p>Internal diagnostics only. Do not share this URL.</p>
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-top: 2rem;">
        <div class="vuln-box">
            <span class="vuln-label">Vulnerability Spot: SSTI</span>
            <p style="font-size: 0.8rem; margin-bottom: 0.5rem;">Render system greetings with local variables.</p>
            <form method="POST" action="/debug/ssti">
                <textarea name="template" placeholder="Enter template (e.g., Hello, {user['username']})"></textarea>
                <button type="submit">Render Template</button>
            </form>
        </div>
        <div class="vuln-box">
            <span class="vuln-label">Vulnerability Spot: XXE</span>
            <p style="font-size: 0.8rem; margin-bottom: 0.5rem;">Upload system status reports in XML format.</p>
            <form method="POST" action="/debug/xxe">
                <textarea name="xml" placeholder="Submit XML report..."></textarea>
                <button type="submit" style="background: var(--accent);">Parse XML</button>
            </form>
        </div>
    </div>
</div>
{footer()}
"""

def debug_result_page(user, title, content):
    return f"""
{header(user)}
<div class="card">
    <h1>{title}</h1>
    <div style="background: #0f172a; padding: 1.5rem; border-radius: 0.5rem; margin-top: 1rem; font-family: monospace; white-space: pre-wrap; border: 1px solid var(--border);">{content}</div>
    <a href="/debug" class="btn" style="margin-top: 2rem;">Back to Debug Area</a>
</div>
{footer()}
"""
