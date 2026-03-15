FROM python:3.14
LABEL authors="murd"

RUN pip install uv

WORKDIR /app

COPY pyproject.toml ./

RUN uv sync

COPY src .

CMD ["uv", "run", "python", "main.py"]
