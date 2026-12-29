from .models import Task


class TaskService:
    @staticmethod
    def create_task(**kwargs) -> Task:
        return Task.objects.create(**kwargs)

    @staticmethod
    def get_task(task_id: int) -> Task:
        return Task.objects.get(id=task_id)

    @staticmethod
    def update_task(task_id: int, **kwargs) -> Task:
        task = Task.objects.get(id=task_id)
        for key, value in kwargs.items():
            setattr(task, key, value)
        task.save()
        return task
    
    @staticmethod
    def delete_task(task_id: int) -> None:
        task = Task.objects.get(id=task_id)
        task.delete()
    @staticmethod
    def list_tasks() -> list[Task]:
        return list(Task.objects.all())
    @staticmethod
    def add_process(task_id: int, process_id: int) -> Task:
        task = Task.objects.get(id=task_id)
        task.process_id = process_id
        task.save()
        return task
    