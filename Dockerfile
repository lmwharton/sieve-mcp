FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml README.md ./
COPY src/ src/
RUN pip install --no-cache-dir .

# Container networking requires an explicit non-loopback bind. HTTP startup still
# fails closed unless SIEVE_MCP_BEARER_TOKEN is supplied at runtime.
ENV PORT=8080
ENV SIEVE_MCP_HTTP_HOST=0.0.0.0
EXPOSE ${PORT}

CMD ["sieve-mcp", "http"]
