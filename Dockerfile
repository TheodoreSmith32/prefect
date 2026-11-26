FROM prefecthq/prefect:3-python3.11

WORKDIR /opt/flows

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./

CMD ["python", "prefect_hk_postgre.py"]
