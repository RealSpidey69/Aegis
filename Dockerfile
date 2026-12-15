FROM node:24-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN --mount=type=secret,id=ca,target=/run/ca.pem NODE_EXTRA_CA_CERTS=/run/ca.pem npm ci
COPY frontend/ ./
RUN npm run build
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=secret,id=ca,target=/run/ca.pem if [ -f /run/ca.pem ]; then export PIP_CERT=/run/ca.pem; fi; pip install --no-cache-dir -r requirements.txt && useradd -m gateway && mkdir /data && chown gateway /data
COPY --chown=gateway backend backend
COPY --chown=gateway policies policies
COPY --from=ui --chown=gateway /ui/dist frontend/dist
USER gateway
ENV DATABASE_URL=sqlite:////data/aegis.db
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0"]
