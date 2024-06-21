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

RUN apt-get update && apt-get install -y --no-install-recommends tini=0.19.0-1 curl ca-certificates git file && \
    rm -rf /var/lib/apt/lists/* && \
    mkdir ${APP}

WORKDIR ${APP}

# Copy and install the requirements file
COPY requirements.txt .
# Install the requirements using pip.
RUN python3 -m pip install --user -r requirements.txt

# Set default values for kubectl and popeye versions and architecture
ARG KUBECTL_VERSION=v1.27.14
ARG POPEYE_VERSION=v0.21.3
ARG HELM_VERSION=v3.13.3
ARG TRIVY_VERSION=0.52.2
ARG ARCH=amd64

# Install kubectl
RUN curl -LO "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${ARCH}/kubectl" && \
    install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl && \
    rm kubectl

# Install popeye
RUN curl -LO "https://github.com/derailed/popeye/releases/download/${POPEYE_VERSION}/popeye_Linux_${ARCH}.tar.gz" && \
    tar -xzf popeye_Linux_${ARCH}.tar.gz -C /usr/local/bin && \
    rm popeye_Linux_${ARCH}.tar.gz

# Install Helm
RUN curl -LO "https://get.helm.sh/helm-${HELM_VERSION}-linux-${ARCH}.tar.gz" && \
    tar -zxvf helm-${HELM_VERSION}-linux-${ARCH}.tar.gz && \
    mv linux-${ARCH}/helm /usr/local/bin/helm && \
    rm -rf linux-${ARCH} helm-${HELM_VERSION}-linux-${ARCH}.tar.gz

# Install Krew
RUN set -x; \
    cd "$(mktemp -d)" && \
    OS="$(uname | tr '[:upper:]' '[:lower:]')" && \
    KREW="krew-${OS}_${ARCH}" && \
    curl -fsSLO "https://github.com/kubernetes-sigs/krew/releases/latest/download/${KREW}.tar.gz" && \
    tar zxvf "${KREW}.tar.gz" && \
    KREW_ROOT="/usr/local/krew" ./"$KREW" install krew

# Install Trivy
# Map Docker architecture to Trivy architecture
RUN case ${ARCH} in \
    "amd64") TRIVY_ARCH="64bit" ;; \
    "arm64") TRIVY_ARCH="ARM64" ;; \
    "arm") TRIVY_ARCH="ARM" ;; \
    "ppc64le") TRIVY_ARCH="PPC64LE" ;; \
    "s390x") TRIVY_ARCH="s390x" ;; \
    *) echo "Unsupported architecture: ${ARCH}" && exit 1 ;; \
    esac && \
    echo "Downloading Trivy for ${TRIVY_ARCH}" && \
    curl -LO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-${TRIVY_ARCH}.tar.gz" && \
    tar -zxvf trivy_${TRIVY_VERSION}_Linux-${TRIVY_ARCH}.tar.gz && \
    mv trivy /usr/local/bin/ && \
    rm trivy_${TRIVY_VERSION}_Linux-${TRIVY_ARCH}.tar.gz

# Add Krew to the PATH
ENV PATH="/usr/local/krew/bin:$PATH"

# Verify installations
RUN kubectl version --client
RUN popeye version
RUN helm version
RUN kubectl krew version
RUN trivy --version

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
RUN apt-get update && apt-get install -y --no-install-recommends git curl && \
    rm -rf /var/lib/apt/lists/*

# Set environment variables
ENV USER=${user}
ENV HOME=/home/${user}
ENV APP=${HOME}/app
ENV PATH=${HOME}/.local/bin:/usr/local/bin:/usr/local/krew/bin:${HOME}/.krew/bin:$PATH
ENV PYTHONUSERBASE=${HOME}/.local
ENV HOST=0.0.0.0
ENV LOG_LEVEL=debug
ENV LOG_PATH=logging.json

ARG PORT=3000
ENV PORT $PORT

# Set Healthcheck
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 CMD ["python3", "health_check.py"]

# Setup non-root user and app directory
RUN groupadd -r ${group} -g ${gid} && \
    useradd -u ${uid} -l -r -g ${group} -s /bin/bash -c "Docker image user" ${user}

RUN mkdir -p ${APP} ${HOME}/.config ${HOME}/.local/share ${HOME}/.cache/helm/repository && \
    chown -R ${user}:${group} ${APP} ${HOME}/.config ${HOME}/.local/share ${HOME}/.cache/helm && \
    rm -rf /tmp/* && chmod -R 1777 /tmp

WORKDIR ${APP}

# Copy pip dependencies into a directory accessible to the non-root user
COPY --from=builder --chown=${user}:${group} /root/.local ${HOME}/.local

# Copy kubectl and popeye from builder stage
COPY --from=builder --chown=${user}:${group} /usr/local/bin/kubectl /usr/local/bin/kubectl
COPY --from=builder --chown=${user}:${group} /usr/local/bin/popeye /usr/local/bin/popeye
COPY --from=builder --chown=${user}:${group} /usr/local/bin/helm /usr/local/bin/helm
COPY --from=builder --chown=${user}:${group} /usr/local/bin/trivy /usr/local/bin/trivy
COPY --from=builder --chown=${user}:${group} /usr/local/krew /usr/local/krew

# Copy the rest of the code.
COPY --chown=${user}:${group} . .

# Verify installations in the final image
# run as root, few issue with krew install script
RUN kubectl krew version

# change own to docker user for krew dir
RUN chown -R ${uid}:${gid} ${HOME}/.krew

# Switch to the non-root user
USER ${uid}:${gid}

# Verify installations in the final image
RUN kubectl version --client
RUN popeye version
RUN helm version
RUN trivy --version

# Install the cost plugin
RUN kubectl krew update && kubectl krew install cost

# Define the port number to expose at build time.
EXPOSE $PORT

# Copy tini from builder stage
COPY --from=builder /usr/bin/tini /usr/bin/tini
# Use tini as the entry point, handling signals and zombie processes.
ENTRYPOINT ["/usr/bin/tini", "--"]

# The command to run the app when the container is started.
CMD uvicorn run:application --workers 1 --host ${HOST} --port ${PORT} --log-config ${LOG_PATH} --log-level ${LOG_LEVEL} --access-log --proxy-headers
