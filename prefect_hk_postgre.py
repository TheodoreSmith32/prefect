from prefect import flow, task
from prefect_sqlalchemy import SqlAlchemyConnector
from sqlalchemy import text

@task(retries=2, retry_delay_seconds=30)
def execute_postgresql_hk(block_name: str):
    """Loads the connection block and runs the EOM function"""
    
    # Load the credentials securely
    database_block = SqlAlchemyConnector.load(block_name)
    
    # Use a context manager to ensure the connection closes properly
    with database_block.get_connection(begin=True) as conn:
        # We use sqlalchemy.text to wrap our function call
        result = conn.execute(text("SELECT hk_delete_transactions_eom();"))
        print("Function executed successfully.")

@flow(name="Daily DB Housekeeping")
def main_housekeeping_flow():
    execute_postgresql_hk("pg-housekeeping-block")

if __name__ == "__main__":
    # .serve() is the magic that keeps the script running in WSL
    main_housekeeping_flow.serve(
        name="postgre-eom-cleanup",
        cron="0 14 * * *", # This schedules it for 2 AM every day
        tags=["development", "housekeeping"]
    )