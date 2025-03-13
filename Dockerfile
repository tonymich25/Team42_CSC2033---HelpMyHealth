FROM python:3.8-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
RUN flask db init
RUN flask db migrate
RUN flask db upgrade
EXPOSE 5001
CMD ["python", "app.py"]