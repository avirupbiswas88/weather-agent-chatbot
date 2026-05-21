# Secure, production-ready python foundation
FROM python:3.11-slim as builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends gcc build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.11-slim as runner
WORKDIR /app

COPY --from=builder /root/.local /root/.local
COPY src/ ./src/

ENV PATH=/root/.local/bin:$PATH

# OpenShift non-root compliance enforcement configurations
RUN chgrp -R 0 /app && chmod -R g=u /app
USER 1001

# Expose both backend container gateway and UI entry points
EXPOSE 8080
EXPOSE 7860

# Default deployment points to the API Gateway. Overridden in Helm for UI pods.
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8080"]
