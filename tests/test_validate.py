from rhb.synth.generate import generate_tasks
from rhb.synth.validate import validate_task


def test_all_template_tasks_validate():
    tasks = generate_tasks()
    for task in tasks:
        errs = validate_task(task)
        assert not errs, f"{task.task_id}: {errs}"
