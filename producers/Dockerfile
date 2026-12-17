FROM python:3.14-slim

WORKDIR /app

COPY domotic_log_producer.py .

RUN mkdir logs

CMD ["python", "-u", "domotic_log_producer.py"]