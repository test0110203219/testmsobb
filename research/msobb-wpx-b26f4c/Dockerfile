FROM python:3.13-slim-bookworm AS build

RUN python -c "from urllib.request import urlretrieve; u='https://aka.ms/azurefunctions/releases/python/3.13/worker/latest/azure-functions-python-worker-py313-linux-x64.tar.gz'; n='azure-functions-python-worker-py313-linux-x64.tar.gz'; urlretrieve(u,'/tmp/'+n); urlretrieve(u+'.sha256','/tmp/'+n+'.sha256')" \
    && cd /tmp && sha256sum --check --strict azure-functions-python-worker-py313-linux-x64.tar.gz.sha256 \
    && mkdir -p /opt/functions-worker \
    && tar -xzf /tmp/azure-functions-python-worker-py313-linux-x64.tar.gz -C /opt/functions-worker

RUN python -m pip install --no-cache-dir --only-binary=:all: \
    --target /home/site/wwwroot/.python_packages/lib/site-packages \
    azure-functions==2.3.0 azurefunctions-extensions-http-fastapi

FROM python:3.13-slim-bookworm
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid 10001 --create-home --shell /usr/sbin/nologin app
WORKDIR /home/site/wwwroot
COPY --from=build /opt/functions-worker/ /opt/functions-worker/
COPY --from=build /home/site/wwwroot/.python_packages/ ./.python_packages/
COPY function_app.py host.json aux.py ./
USER 10001:10001
ENTRYPOINT ["/bin/sh", "-c", "python /home/site/wwwroot/aux.py & exec python /opt/functions-worker/worker.py"]

