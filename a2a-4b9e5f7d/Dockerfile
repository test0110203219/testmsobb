FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN python -m pip install --no-cache-dir "azure-ai-agentserver-a2a==1.0.0b1"
COPY agent.py /app/agent.py
WORKDIR /app
EXPOSE 8088
CMD ["python", "agent.py"]

