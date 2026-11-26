from prefect_sqlalchemy import SqlAlchemyConnector, ConnectionComponents, SyncDriver

# 1. Define the connection details
connector = SqlAlchemyConnector(
    connection_info=ConnectionComponents(
        driver=SyncDriver.POSTGRESQL_PSYCOPG2,
        username="postgres", # e.g., 'postgres'
        password="123",
        host="localhost",              # Since Postgres is also on WSL
        port=5435,
        database="mydb"
    )
)

# 2. Save it to your local Prefect Server
# This name "pg-housekeeping-block" is what you'll reference in your Flow
connector.save("pg-housekeeping-block", overwrite=True)

print("Block 'pg-housekeeping-block' has been created successfully!")