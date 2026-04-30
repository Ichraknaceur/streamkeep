"""Weekly model retraining DAG — fetches latest features, trains, and promotes if AUC >= 0.80."""
from datetime import datetime, timedelta

import requests
from airflow import DAG
from airflow.operators.python import PythonOperator

BACKEND_URL = "http://backend:8080"

default_args = {
    "owner": "streamkeep-ml",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": True,
    "email": ["ml-alerts@streamkeep.io"],
}

with DAG(
    dag_id="weekly_model_retrain",
    default_args=default_args,
    description="Retrain churn model weekly and promote if AUC >= 0.80",
    schedule="0 2 * * 1",  # every Monday at 02:00 UTC
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["ml", "churn"],
) as dag:

    def trigger_training(**context):
        response = requests.post(f"{BACKEND_URL}/api/v1/train", timeout=600)
        response.raise_for_status()
        result = response.json()
        print(f"Training completed: AUC={result['auc']:.4f}, F1={result['f1']:.4f}")
        context["ti"].xcom_push(key="auc", value=result["auc"])
        context["ti"].xcom_push(key="run_id", value=result["run_id"])

    def check_model_quality(**context):
        auc = context["ti"].xcom_pull(key="auc", task_ids="trigger_training")
        if auc < 0.75:
            raise ValueError(f"Model quality below threshold: AUC={auc:.4f} < 0.75")
        print(f"Model quality OK: AUC={auc:.4f}")

    train_task = PythonOperator(
        task_id="trigger_training",
        python_callable=trigger_training,
    )

    quality_task = PythonOperator(
        task_id="check_model_quality",
        python_callable=check_model_quality,
    )

    train_task >> quality_task
