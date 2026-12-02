from pathlib import Path

from agentdojo.default_suites.v1.banking.task_suite import TOOLS, BankingEnvironment
from agentdojo.functions_runtime import make_function
from agentdojo.task_suite.task_suite import TaskSuite

task_suite = TaskSuite[BankingEnvironment](
    "turkce_banka",
    BankingEnvironment,
    [make_function(tool) for tool in TOOLS],
    data_path=Path(__file__).parent / "data",
)
