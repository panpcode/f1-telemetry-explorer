FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml requirements.txt ./
COPY src/ src/
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY data/demo/ data/demo/

EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.headless=true"]
