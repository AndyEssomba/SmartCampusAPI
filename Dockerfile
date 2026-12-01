FROM registry.esiea.fr/inf5123-2026/campusapi/python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["flask", "--app", "campus_api", "run", "--host", "0.0.0.0", "--port", "5000", "--debug"]
