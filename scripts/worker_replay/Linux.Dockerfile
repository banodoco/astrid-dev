# CPU-only dependencies for 38-L7. The controller supplies source via standard input.
FROM python:3.11.18-slim
RUN python -m pip install --no-cache-dir --disable-pip-version-check \
    attrs==26.1.0 iniconfig==2.3.1 jsonschema==4.25.1 \
    jsonschema-specifications==2025.9.1 packaging==26.4 pluggy==1.7.0 \
    Pygments==2.21.0 pytest==9.0.2 pytest-timeout==2.4.0 PyYAML==6.0.3 \
    referencing==0.36.2 rpds-py==2026.9.1 setuptools==80.9.0 \
    typing_extensions==4.16.0 && python -m pip check
ENV PYTHONDONTWRITEBYTECODE=1 HOME=/tmp LANG=C.UTF-8
WORKDIR /tmp
USER 1000:1000
