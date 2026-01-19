import sys
import os

sys.path.append(os.path.abspath("."))

from dags.daily_etl_dag import dag

print("\n" + "="*50)
print(f" AIRFLOW DAG ANALİZİ: {dag.dag_id}")
print("="*50)

print(f"Zamanlama (Schedule): {dag.schedule_interval}")
print(f"Tekrar Deneme (Retries): {dag.default_args.get('retries')} kez")
print("-" * 50)

print("\n GÖREVLER VE BAĞLILIKLAR (SCHEMA):")
for task in dag.tasks:
    print(f"\n [Görev]: {task.task_id}")
    print(f"    Çaliştiracaği Fonksiyon: {task.python_callable.__name__}")
    

    downstream_tasks = task.downstream_task_ids
    if downstream_tasks:
        print(f"   Buradan Şuraya Gider -> {list(downstream_tasks)}")
    else:
        print("   (Bu Son Görev)")

print("\n" + "="*50)
print("SONUÇ: DAG dosyasi hatasiz yüklendi ve zincir kuruldu!")
print("="*50 + "\n")