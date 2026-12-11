FROM ros:lyrical

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install -y python3-pip && \
    python3 -m pip install --break-system-packages paho-mqtt && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

CMD ["bash"]
