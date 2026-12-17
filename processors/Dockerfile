FROM python:3.14-slim

WORKDIR /app

COPY domotic_log_processor.py .
COPY DBConnection.py .

RUN pip install --no-cache-dir filelock pymongo

CMD ["python", "-u", "domotic_log_processor.py"]