FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY proto ./proto
COPY static ./static

RUN python -m grpc_tools.protoc -Iproto --python_out=app/grpc_generated --grpc_python_out=app/grpc_generated proto/recommendations.proto \
    && sed -i 's/^import recommendations_pb2 as /from app.grpc_generated import recommendations_pb2 as /' app/grpc_generated/recommendations_pb2_grpc.py

CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
