"""
serve_dashboard.py – Enkel utviklingsserver for å forhåndsvise dashboardet.
Kjør: python serve_dashboard.py
Åpne: http://localhost:3000
"""
import http.server
import socketserver
import os
import webbrowser

PORT = 3000
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def log_message(self, format, *args):
        print(f"  📡 {args[0]}")


if __name__ == "__main__":
    print(f"\n🪙 KryptoBot Dashboard")
    print(f"{'─' * 40}")
    print(f"  🌐 http://localhost:{PORT}")
    print(f"  📂 Serverer: {DIR}")
    print(f"  ⏹  Ctrl+C for å stoppe\n")

    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        webbrowser.open(f"http://localhost:{PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n👋 Server stoppet.")
