import unittest
from airflow.models import DagBag

class TestPostgresBackupDag(unittest.TestCase):
    def setUp(self):
        self.dagbag = DagBag(dag_folder='dags/', include_examples=False)

    def test_dag_loaded(self):
        dag = self.dagbag.get_dag(dag_id='postgres_backup_to_s3')
        self.assertIsNotNone(dag)
        self.assertEqual(len(dag.tasks), 8) # 2 DBs * 4 tasks per DB

    def test_dag_syntax_errors(self):
        self.assertEqual(len(self.dagbag.import_errors), 0, f"Import errors: {self.dagbag.import_errors}")

if __name__ == "__main__":
    unittest.main()
