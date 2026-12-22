import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

os.chdir(os.path.dirname(os.path.abspath(__file__)))

FILES = {'/api/comments': 'comments.json', '/api/messages': 'messages.json'}
# отдаём только эти типы: server.py и .json скачать нельзя
ALLOWED = ('.html', '.css', '.js', '.jpg', '.jpeg', '.png')


def read(name):
    try:
        with open(name, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []


class Handler(SimpleHTTPRequestHandler):
    def send_json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_head(self):
        path = self.path.split('?')[0].split('#')[0]
        if path != '/' and not path.lower().endswith(ALLOWED):
            self.send_error(404)
            return None
        return super().send_head()

    def do_GET(self):
        if self.path in FILES:
            self.send_json(read(FILES[self.path]))
        else:
            super().do_GET()

    def do_POST(self):
        if self.path not in FILES:
            return self.send_json({'error': 'not found'}, 404)
        if self.headers.get_content_type() != 'application/json':
            return self.send_json({'error': 'bad type'}, 415)
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 4000:
                raise ValueError
            text = json.loads(self.rfile.read(length))['text'].strip()
            if not 0 < len(text) <= 300:
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.send_json({'error': 'bad request'}, 400)
        items = read(FILES[self.path])
        items.append(text)
        with open(FILES[self.path], 'w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False)
        self.send_json({'ok': True}, 201)


# один поток: записи идут по очереди, чтобы комментарии не терялись
print('Откройте http://127.0.0.1:8000')
HTTPServer(('0.0.0.0', int(os.environ.get('PORT', 8000))), Handler).serve_forever()
