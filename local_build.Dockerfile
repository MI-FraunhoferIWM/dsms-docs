FROM python:3.12-slim

WORKDIR /app
COPY setup.cfg setup.py README.md ./
RUN pip install --no-cache-dir .

CMD ["sphinx-autobuild", "--host", "0.0.0.0", "--port", "8000", "docs", "docs/_build/html"]
