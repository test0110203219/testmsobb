FROM python:3.13-slim-bookworm AS build

COPY worker-release-url.txt /tmp/worker-release-url.txt
RUN python -c "from pathlib import Path; from urllib.request import urlretrieve; u=Path('/tmp/worker-release-url.txt').read_text().strip(); urlretrieve(u,'/tmp/azure-functions-python-worker-py313-linux-x64.tar.gz'); urlretrieve(u+'.sha256','/tmp/azure-functions-python-worker-py313-linux-x64.tar.gz.sha256')" \
    && cd /tmp && sha256sum --check --strict azure-functions-python-worker-py313-linux-x64.tar.gz.sha256 \
    && mkdir -p /opt/functions-worker \
    && tar -xzf azure-functions-python-worker-py313-linux-x64.tar.gz -C /opt/functions-worker

COPY requirements.txt /tmp/requirements.txt
RUN python -m pip install --no-cache-dir --only-binary=:all: \
    --target /home/site/wwwroot/.python_packages/lib/site-packages \
    -r /tmp/requirements.txt

FROM python:3.13-slim-bookworm
WORKDIR /home/site/wwwroot
COPY --from=build /opt/functions-worker/ /opt/functions-worker/
COPY --from=build /home/site/wwwroot/.python_packages/ ./.python_packages/
COPY function_app.py host.json ./
ENTRYPOINT ["python", "/opt/functions-worker/worker.py"]

