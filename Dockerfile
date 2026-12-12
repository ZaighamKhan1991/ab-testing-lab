FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN python -m pip install --no-cache-dir -r requirements-lock.txt && python -m pip install --no-cache-dir .
CMD ["python", "-m", "ab_testing_lab.experiment", "--worlds", "10"]
