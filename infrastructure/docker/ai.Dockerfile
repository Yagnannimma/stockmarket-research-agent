FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY python_services ./python_services
EXPOSE 9000
CMD ["uvicorn", "python_services.app:app", "--host", "0.0.0.0", "--port", "9000"]
