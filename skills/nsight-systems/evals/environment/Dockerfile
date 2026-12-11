FROM python:3.12-slim-bookworm

# Latest external release checked against NVIDIA's public download page and
# https://developer.download.nvidia.com/devtools/repos/ubuntu2204/amd64/Packages.gz
# on 2026-11-09. Pin the artifact so every trial uses identical tool bytes.
ARG NSYS_VERSION=2026.6.1
ARG NSYS_DEB_URL=https://developer.download.nvidia.com/devtools/repos/ubuntu2204/amd64/NsightSystems-linux-cli-public-2026.6.1.218-39266636.deb
ARG NSYS_DEB_SHA256=e71440978244e3883fc769da91a44a03451129ce21988d0db656a6bf7c1cb56b

RUN test "$(uname -m)" = x86_64 \
    && apt-get -o Acquire::Retries=3 update \
    && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
       ca-certificates curl git openssh-client libglib2.0-0 libstdc++6 libnuma1 unzip xz-utils \
    && curl --fail --location --retry 3 --connect-timeout 30 \
       "$NSYS_DEB_URL" -o /tmp/nsys.deb \
    && echo "$NSYS_DEB_SHA256  /tmp/nsys.deb" | sha256sum --check - \
    && apt-get install -y --no-install-recommends /tmp/nsys.deb \
    && rm -f /tmp/nsys.deb \
    && rm -rf /var/lib/apt/lists/*

ENV NSYS_PATH=/opt/nvidia/nsight-systems-cli/${NSYS_VERSION}/target-linux-x64
ENV NSYSPYTHONEXE=/opt/nsys-python/bin/python
ENV PATH="${NSYS_PATH}:${PATH}"

# NSYSPYTHONEXE makes Nsys use the prepared interpreter instead of creating a
# dependency environment under each trial's fresh HOME. Agent Python is unchanged.
RUN python3 -m venv /opt/nsys-python \
    && "$NSYSPYTHONEXE" "$NSYS_PATH/python/packages/nsys_recipe/install.py" \
       --current --no-jupyter --no-dask \
    && "$NSYSPYTHONEXE" -m pip install --no-cache-dir \
       -r "$NSYS_PATH/python/packages/nsys_query/requirements.txt"

# The build context contains only environment setup, never skills or reports.
COPY setup /opt/nsys-eval-setup
RUN python3 /opt/nsys-eval-setup/check_runtime.py

WORKDIR /workspace


# Conditional native-agent bootstrap candidate; original Nsight setup above is unchanged.
# Use the existing managed-runtime release, retaining exact metadata and asset hashes.
# No Node/npm runtime installation is needed when these native versions are visible.
RUN set -eu; \
    test "$(uname -s)" = Linux; \
    test "$(uname -m)" = x86_64; \
    runtime_dist="$(mktemp -d)"; \
    runtime_base=https://urm.nvidia.com/artifactory/it-automation-generic/skillevaluator/v1.5.6; \
    for runtime_file in install.sh runtime-manifest.json checksums.txt \
        skillevaluator-runtime-codex-linux-x86_64.tar.gz; do \
        curl --proto '=https' --tlsv1.2 --fail --silent --show-error \
            --retry 3 --connect-timeout 30 --max-time 300 --max-filesize 100000000 \
            "$runtime_base/$runtime_file" -o "$runtime_dist/$runtime_file"; \
    done; \
    (cd "$runtime_dist"; printf '%s\n' \
        'a0e82ee133cf45f1413b93de6662d5463ffcae6efbdb21d48722f6dde860b53b  install.sh' \
        'a52a4c0eea485f32ec79f3b3df725749d75ad1a213ad95828bb009b6133559ac  runtime-manifest.json' \
        '8f8c0e55786a17f8932ceb1db2c2611dd14770d4b271979ba758d49870e43cfc  checksums.txt' \
        '6b4576a1ee79a7ad10f7cbfba315b40371ca93d533594342d68027b658a04af8  skillevaluator-runtime-codex-linux-x86_64.tar.gz' \
        | sha256sum --check --strict -); \
    test "$(wc -c < "$runtime_dist/skillevaluator-runtime-codex-linux-x86_64.tar.gz")" -eq 79958640; \
    SKILLEVALUATOR_LOCAL_DIST_DIR="$runtime_dist" bash "$runtime_dist/install.sh" \
        --runtime-only --agents codex --version v1.5.6 \
        --from-local-dist --runtime-dir /opt/skillevaluator/runtimes; \
    for runtime_bin in codex rg; do \
        test -x "/opt/skillevaluator/runtimes/codex/bin/$runtime_bin"; \
        test ! -e "/usr/local/bin/$runtime_bin"; \
        ln -s "/opt/skillevaluator/runtimes/codex/bin/$runtime_bin" "/usr/local/bin/$runtime_bin"; \
    done; \
    rm -rf "$runtime_dist"

# A child process checks exact metadata/binaries and prepared Nsys as UID/GID1000,
# with a new HOME and no model credentials. This does not change the image USER.
RUN python3 -c 'import os; os.setgid(1000); os.setuid(1000); os.execvp("python3", ["python3", "/opt/nsys-eval-setup/check_agent_runtime.py"])'
