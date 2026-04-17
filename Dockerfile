FROM python:3.11-slim

WORKDIR /app

RUN pip install requests flask

COPY app.py /app/app.py
COPY run.sh /app/run.sh

RUN chmod +x /app/run.sh

CMD ["/app/run.sh"]
