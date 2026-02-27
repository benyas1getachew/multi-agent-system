FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY mas ./mas
COPY knowledge ./knowledge
COPY run.py ./

# seed the kb at build so the container has notes to answer from
RUN python knowledge/seed.py

EXPOSE 8000
CMD ["uvicorn", "mas.api:app", "--host", "0.0.0.0", "--port", "8000"]
