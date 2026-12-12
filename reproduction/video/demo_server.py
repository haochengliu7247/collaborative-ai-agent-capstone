"""Run the actual TraceLab app with an isolated recording-session operator."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

APP = Path(__file__).resolve().parents[2] / "outputs/assignment5_coding/generated_application"
sys.path.insert(0, str(APP))

from waitress import serve
from webapp.app import create_app

with TemporaryDirectory(prefix="tracelab-demo-") as runtime_dir:
    app = create_app({"RUNTIME_DIR": runtime_dir})
    serve(app, host="127.0.0.1", port=int(sys.argv[1]), threads=4)
