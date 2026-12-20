# Pinned environment for rebuilding the reports and running the API/CLI.
#   docker build -t hea-design .
#   docker run --rm hea-design hea predict W=35 Mo=21.4 Ta=28.8 Nb=8.4 V=6.4
#   docker run --rm -v "$PWD/reports:/app/reports" hea-design hea reports
# The MACE extra (torch) is deliberately not installed; its results are committed.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 MPLBACKEND=Agg
WORKDIR /app

COPY requirements.txt .
RUN pip install --only-binary=:all: -r requirements.txt

COPY . .
RUN pip install --no-deps -e . && hea list > /dev/null

CMD ["hea", "list"]
