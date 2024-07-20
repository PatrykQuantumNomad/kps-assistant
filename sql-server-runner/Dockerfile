# Dockerfile for a Python application
# Author: Patryk Golabek
# Copyright: Translucent Computing Inc. 2024

# Define the Python version to use at build time. Default is set to 3.9-slim
ARG PYTHON_VERSION=3.9.19-slim-bookworm

# Use the Python version as defined in PYTHON_VERSION
FROM python:${PYTHON_VERSION} AS builder

LABEL maintainer="Patryk Golabek <patryk@translucentcomputing.com>"

ENV APP=/app \
    PATH=/root/.local/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends tini=0.19.0-1 && \
    rm -rf /var/lib/apt/lists/* && \
    mkdir ${APP}

WORKDIR ${APP}

# Copy and install the requirements file
COPY requirements.txt .
# Install the requirements using pip.
RUN python3 -m pip install --user -r requirements.txt

# --- New Stage: Final Image ---

FROM python:${PYTHON_VERSION}

# Non-root user for security purposes.
#
# UIDs below 10,000 are a security risk, as a container breakout could result
# in the container being ran as a more privileged user on the host kernel with
# the same UID.
#
# Static GID/UID is also useful for chown'ing files outside the container where
# such a user does not exist.
ARG user=nonroot
ARG group=nonroot
ARG uid=10001
ARG gid=10000

# Install git in the final stage
RUN apt-get update && apt-get install -y --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Set environment variables
ENV USER=${user}
ENV HOME=/home/${user}
ENV APP=${HOME}/app
ENV PATH=${HOME}/.local/bin:/usr/local/bin:$PATH
ENV PYTHONUSERBASE=${HOME}/.local
ENV HOST=0.0.0.0
ENV LOG_LEVEL=debug
ENV LOG_PATH=logging.json
ENV MPLCONFIGDIR=/tmp/matplotlib

ARG PORT=3000
ENV PORT $PORT

# Set Healthcheck
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 CMD ["python3", "health_check.py"]

# Setup non-root user and app directory
RUN groupadd -r ${group} -g ${gid} && \
    useradd -u ${uid} -l -r -g ${group} -s /bin/bash -c "Docker image user" ${user}

RUN mkdir -p ${APP} ${MPLCONFIGDIR} && \
    rm -rf /tmp/* && chmod -R 1777 /tmp

WORKDIR ${APP}

# Copy pip dependencies into a directory accessible to the non-root user
COPY --from=builder --chown=${user}:${group} /root/.local ${HOME}/.local

# Copy the rest of the code.
COPY --chown=${user}:${group} . .

# Switch to the non-root user
USER ${uid}:${gid}

# Define the port number to expose at build time.
EXPOSE $PORT

# Copy tini from builder stage
COPY --from=builder /usr/bin/tini /usr/bin/tini
# Use tini as the entry point, handling signals and zombie processes.
ENTRYPOINT ["/usr/bin/tini", "--"]

# The command to run the app when the container is started.
CMD uvicorn run:application --workers 1 --host ${HOST} --port ${PORT} --log-config ${LOG_PATH} --log-level ${LOG_LEVEL} --access-log --proxy-headers
