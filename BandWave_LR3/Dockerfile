FROM python:3.12-slim
WORKDIR /code
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt requirements-lr2.txt requirements-lr3.txt ./
RUN pip install --no-cache-dir -r requirements-lr3.txt
COPY app ./app
COPY proto ./proto
COPY static ./static
