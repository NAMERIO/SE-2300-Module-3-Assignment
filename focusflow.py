import json
import os
from typing import List, Optional


class Reflection:
    """Captures a user's reflection after completing a task."""

    def __init__(self, rating: float, comment: str) -> None:
        self.rating = rating
        self.comment = comment

    def to_dict(self) -> dict:
        return {"rating": self.rating, "comment": self.comment}


class Task:
    """Represents a single task with optional reflection."""

    def __init__(self, title: str, due_date: str, estimated_time: int) -> None:
        self.title = title
        self.due_date = due_date
        self.estimated_time = estimated_time
        self.completed = False
        self.reflection: Optional[Reflection] = None

    def mark_completed(self, reflection: Reflection) -> None:
        self.completed = True
        self.reflection = reflection

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "due_date": self.due_date,
            "estimated_time": self.estimated_time,
            "completed": self.completed,
            "reflection": self.reflection.to_dict() if self.reflection else None,
        }

    def __repr__(self) -> str:
        return (
            f"Task(title={self.title!r}, due_date={self.due_date!r}, "
            f"estimated_time={self.estimated_time}, completed={self.completed})"
        )


class StorageManager:
    """Handles JSON persistence for tasks."""

    FILE_NAME = "tasks.json"

    @staticmethod
    def save_tasks(task_list: List[Task]) -> None:
        with open(StorageManager.FILE_NAME, "w") as file:
            json.dump([task.to_dict() for task in task_list], file, indent=4)

    @staticmethod
    def load_tasks() -> List[Task]:
        if not os.path.exists(StorageManager.FILE_NAME):
            return []

        with open(StorageManager.FILE_NAME, "r") as file:
            data = json.load(file)

        tasks: List[Task] = []
        for item in data:
            task = Task(item["title"], item["due_date"], item["estimated_time"])
            task.completed = bool(item.get("completed", False))

            if item.get("reflection"):
                reflection = Reflection(
                    float(item["reflection"].get("rating", 0)),
                    str(item["reflection"].get("comment", "")),
                )
                task.reflection = reflection

            tasks.append(task)

        return tasks


class TaskManager:
    """Orchestrates task CRUD and user interaction."""

    def __init__(self) -> None:
        self.task_list: List[Task] = StorageManager.load_tasks()

    def _prompt_positive_int(self, prompt: str) -> Optional[int]:
        """Prompt user for a non-negative integer; return None on failure."""
        try:
            value = int(input(prompt))
            if value < 0:
                print("Value must be 0 or positive.")
                return None
            return value
        except ValueError:
            print("Invalid number.")
            return None

    def _prompt_float_in_range(
        self, prompt: str, min_val: float, max_val: float
    ) -> Optional[float]:
        """Prompt user for a float within [min_val, max_val]."""
        try:
            value = float(input(prompt))
            if not (min_val <= value <= max_val):
                print(f"Value must be between {min_val} and {max_val}.")
                return None
            return value
        except ValueError:
            print("Invalid number.")
            return None

    def _prompt_task_index(self, prompt: str) -> Optional[int]:
        """Prompt user for a task number and return 0-based index."""
        try:
            idx = int(input(prompt)) - 1
            if idx < 0 or idx >= len(self.task_list):
                print("Selection out of range.")
                return None
            return idx
        except ValueError:
            print("Invalid selection.")
            return None

    def add_task(self) -> None:
        title = input("Enter task title: ")
        due_date = input("Enter due date (YYYY-MM-DD): ")

        estimated_time = self._prompt_positive_int("Enter estimated time (minutes): ")
        if estimated_time is None:
            return

        new_task = Task(title, due_date, estimated_time)
        self.task_list.append(new_task)
        StorageManager.save_tasks(self.task_list)
        print("Task added successfully.")

    def view_tasks(self) -> None:
        if not self.task_list:
            print("No tasks available.")
            return

        for index, task in enumerate(self.task_list, start=1):
            status = "Completed" if task.completed else "Pending"
            print(
                f"{index}. {task.title} | Due: {task.due_date} | "
                f"Time: {task.estimated_time} min | Status: {status}"
            )
            if task.reflection:
                print(f"   Reflection Rating: {task.reflection.rating}")
                print(f"   Reflection Comment: {task.reflection.comment}")

    def edit_task(self) -> None:
        self.view_tasks()
        idx = self._prompt_task_index("Enter task number to edit: ")
        if idx is None:
            return

        task = self.task_list[idx]
        new_title = input("Enter new title (leave blank to keep current): ")
        new_due_date = input("Enter new due date (leave blank to keep current): ")

        if new_title:
            task.title = new_title
        if new_due_date:
            task.due_date = new_due_date

        StorageManager.save_tasks(self.task_list)
        print("Task updated successfully.")

    def delete_task(self) -> None:
        self.view_tasks()
        idx = self._prompt_task_index("Enter task number to delete: ")
        if idx is None:
            return

        self.task_list.pop(idx)
        StorageManager.save_tasks(self.task_list)
        print("Task deleted successfully.")

    def complete_task(self) -> None:
        self.view_tasks()
        idx = self._prompt_task_index("Enter task number to complete: ")
        if idx is None:
            return

        task = self.task_list[idx]
        if task.completed:
            print("Task already completed.")
            return

        rating = self._prompt_float_in_range("Enter reflection rating (1-5): ", 1, 5)
        if rating is None:
            return

        comment = input("Enter reflection comment: ")
        task.mark_completed(Reflection(rating, comment))

        StorageManager.save_tasks(self.task_list)
        print("Task completed and reflection saved.")


MENU_OPTIONS = {
    "1": "add_task",
    "2": "view_tasks",
    "3": "edit_task",
    "4": "delete_task",
    "5": "complete_task",
}


def main() -> None:
    """Entry point: display menu and dispatch user choice."""
    manager = TaskManager()

    while True:
        print("\n--- FocusFlow Menu ---")
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Edit Task")
        print("4. Delete Task")
        print("5. Complete Task")
        print("6. Exit")

        choice = input("Select an option: ")

        if choice == "6":
            print("Goodbye!")
            break

        method_name = MENU_OPTIONS.get(choice)
        if method_name:
            getattr(manager, method_name)()
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
