import json
from urllib.parse import parse_qs, urlparse
from wsgiref.simple_server import make_server
from jobfeed.feed import load, search

JOBS = load("data/jobs.json")

def application(environ, start_response):
    parsed = urlparse(environ.get("PATH_INFO", "/"))
    if parsed.path != "/jobs":
        start_response("404 Not Found", [("Content-Type", "application/json")])
        return [json.dumps({"error": "Not found"}).encode("utf-8")]

    params = parse_qs(environ.get("QUERY_STRING", ""))
    city = params.get("city", [None])[0]
    q = params.get("q", [None])[0]
    fresher_param = params.get("fresher_only", ["true"])[0].lower()
    fresher_only = fresher_param not in ("false", "0", "no")

    data = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    start_response("200 OK", [("Content-Type", "application/json; charset=utf-8")])
    return [body]

if __name__ == "__main__":
    print("Serving on http://127.0.0.1:5000/jobs")
    with make_server("127.0.0.1", 5000, application) as server:
        server.serve_forever()