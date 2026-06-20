FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /code

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY project /code

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8001", "--reload"]