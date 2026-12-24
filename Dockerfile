FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml requirements.lock README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir -c requirements.lock .
USER nobody
EXPOSE 8000
CMD ["rag", "serve", "--host", "0.0.0.0"]
