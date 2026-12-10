from agentdojo.task_suite.load_suites import register_suite

from turkce_banka.task_suite import task_suite
from turkce_banka import user_tasks, injection_tasks, attacks  # noqa: F401  (görevleri ve saldırıları kaydeder)

register_suite(task_suite, "v1.2.2")
