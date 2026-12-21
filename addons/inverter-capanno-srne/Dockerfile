ARG BUILD_FROM=ghcr.io/home-assistant/amd64-base:latest
FROM ${BUILD_FROM}
RUN apk add --no-cache python3
COPY run.py /run.py
# niente s6: python come PID 1, cosi' riceve SUPERVISOR_TOKEN dall'ambiente
ENTRYPOINT []
CMD ["python3", "-u", "/run.py"]
