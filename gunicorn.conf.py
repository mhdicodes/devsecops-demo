import os

import gunicorn

# Do not show the server version in the "Server" header
gunicorn.SERVER = "webserver"

bind = f"{os.environ.get('APP_HOST', '127.0.0.1')}:5000"
workers = 2
threads = 2
timeout = 30
limit_request_line = 4094
accesslog = "-"
