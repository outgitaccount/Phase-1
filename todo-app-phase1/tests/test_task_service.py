"""
Tests for the TaskService
"""
import pytest
import os
import sys
import tempfile
from datetime import datetime, timedelta

# Add the src directory to the path to import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from services.task_service import TaskService
from models import Task


def get_unique_test_file():
    """Helper function to get a unique temporary file for each test"""
    return os.path.join(tempfile.mkdtemp(), "test_tasks.json")


def test_task_service_initialization():
    """Test that TaskService initializes correctly"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)
    assert service is not None
    assert service.tasks == []


def test_create_task():
    """Test creating a task through the service"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    task = service.create_task(
        title="Test Task",
        description="Test Description",
        priority="High",
        category="Work",
        due_date=datetime.now(),
        recurring="None"
    )

    assert task.id == 1
    assert task.title == "Test Task"
    assert task.description == "Test Description"
    assert task.priority == "High"
    assert task.category == "Work"
    assert task.recurring == "None"
    assert task.completed == False
    assert len(service.tasks) == 1


def test_create_task_required_fields():
    """Test creating a task with only required fields"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    task = service.create_task(title="Minimal Task")

    assert task.id == 1
    assert task.title == "Minimal Task"
    assert task.priority == "Medium"  # Default
    assert task.recurring == "None"  # Default
    assert task.completed == False  # Default
    assert len(service.tasks) == 1


def test_create_task_invalid_title():
    """Test that creating a task with empty title raises ValueError"""
    service = TaskService()

    try:
        service.create_task(title="")
        assert False, "Expected ValueError for empty title"
    except ValueError as e:
        assert "Task title cannot be empty" in str(e)


def test_get_all_tasks():
    """Test getting all tasks"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    # Create a few tasks
    service.create_task(title="Task 1")
    service.create_task(title="Task 2")
    service.create_task(title="Task 3")

    tasks = service.get_all_tasks()

    assert len(tasks) == 3
    assert tasks[0].title == "Task 1"
    assert tasks[1].title == "Task 2"
    assert tasks[2].title == "Task 3"


def test_get_task_by_id():
    """Test getting a task by its ID"""
    service = TaskService()

    # Create a few tasks
    task1 = service.create_task(title="Task 1")
    task2 = service.create_task(title="Task 2")

    # Retrieve by ID
    retrieved_task = service.get_task_by_id(task1.id)
    assert retrieved_task is not None
    assert retrieved_task.id == task1.id
    assert retrieved_task.title == "Task 1"

    # Try to retrieve non-existent task
    non_existent = service.get_task_by_id(999)
    assert non_existent is None


def test_update_task():
    """Test updating a task"""
    service = TaskService()

    # Create a task
    original_task = service.create_task(
        title="Original Task",
        description="Original Description",
        priority="Low",
        category="Personal"
    )

    # Update the task
    updated_task = service.update_task(
        task_id=original_task.id,
        title="Updated Task",
        description="Updated Description",
        priority="High",
        category="Work"
    )

    assert updated_task is not None
    assert updated_task.id == original_task.id
    assert updated_task.title == "Updated Task"
    assert updated_task.description == "Updated Description"
    assert updated_task.priority == "High"
    assert updated_task.category == "Work"

    # Verify the task in the service was also updated
    retrieved_task = service.get_task_by_id(original_task.id)
    assert retrieved_task.title == "Updated Task"


def test_update_nonexistent_task():
    """Test updating a task that doesn't exist"""
    service = TaskService()

    result = service.update_task(
        task_id=999,
        title="Updated Task"
    )

    assert result is None


def test_delete_task():
    """Test deleting a task"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    # Create a few tasks
    task1 = service.create_task(title="Task 1")
    task2 = service.create_task(title="Task 2")
    task3 = service.create_task(title="Task 3")

    assert len(service.tasks) == 3

    # Delete a task
    success = service.delete_task(task2.id)

    assert success is True
    assert len(service.tasks) == 2

    # Verify the deleted task is gone
    remaining_tasks = service.get_all_tasks()
    task_titles = [task.title for task in remaining_tasks]
    assert "Task 1" in task_titles
    assert "Task 2" not in task_titles
    assert "Task 3" in task_titles


def test_delete_nonexistent_task():
    """Test deleting a task that doesn't exist"""
    service = TaskService()

    success = service.delete_task(999)

    assert success is False


def test_toggle_completion():
    """Test toggling task completion status"""
    service = TaskService()

    # Create a task
    task = service.create_task(title="Test Task")
    assert task.completed == False

    # Toggle completion (should become True)
    toggled_task = service.toggle_completion(task.id)
    assert toggled_task is not None
    assert toggled_task.completed == True

    # Toggle again (should become False)
    toggled_task = service.toggle_completion(task.id)
    assert toggled_task is not None
    assert toggled_task.completed == False


def test_toggle_completion_nonexistent():
    """Test toggling completion of a non-existent task"""
    service = TaskService()

    result = service.toggle_completion(999)

    assert result is None


def test_search_tasks():
    """Test searching tasks by keyword"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    # Create tasks
    service.create_task(title="Buy groceries")
    service.create_task(title="Walk the dog")
    service.create_task(title="Buy milk")
    service.create_task(title="Clean house")

    # Search for tasks containing "buy"
    results = service.search_tasks("buy")

    assert len(results) == 2
    result_titles = [task.title.lower() for task in results]
    assert "buy groceries" in result_titles
    assert "buy milk" in result_titles


def test_filter_tasks():
    """Test filtering tasks by various criteria"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    # Create tasks with different properties
    task1 = service.create_task(title="High Priority Task", priority="High", category="Work")
    task1.completed = False  # Set completion status after creation

    task2 = service.create_task(title="Low Priority Task", priority="Low", category="Personal")
    task2.completed = True  # Set completion status after creation

    task3 = service.create_task(title="Medium Priority Task", priority="Medium", category="Work")
    task3.completed = False  # Set completion status after creation

    task4 = service.create_task(title="Another Completed Task", priority="High", category="Personal")
    task4.completed = True  # Set completion status after creation

    # Filter by completion status
    incomplete_tasks = service.filter_tasks(completed=False)
    assert len(incomplete_tasks) == 2
    for task in incomplete_tasks:
        assert task.completed == False

    # Filter by priority
    high_priority_tasks = service.filter_tasks(priority="High")
    assert len(high_priority_tasks) == 2
    for task in high_priority_tasks:
        assert task.priority == "High"

    # Filter by category
    work_tasks = service.filter_tasks(category="Work")
    assert len(work_tasks) == 2
    for task in work_tasks:
        assert task.category == "Work"

    # Filter by multiple criteria
    incomplete_work_tasks = service.filter_tasks(completed=False, category="Work")
    assert len(incomplete_work_tasks) == 2  # Two tasks match: task1 and task3
    for task in incomplete_work_tasks:
        assert task.completed == False
        assert task.category == "Work"


def test_sort_tasks():
    """Test sorting tasks by various fields"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    # Create tasks
    service.create_task(title="Task C", priority="Medium", due_date=datetime(2023, 12, 31))
    service.create_task(title="Task A", priority="High", due_date=datetime(2023, 1, 1))
    service.create_task(title="Task B", priority="Low", due_date=datetime(2023, 6, 15))

    # Sort by title (ascending)
    sorted_tasks = service.sort_tasks(sort_by="title", ascending=True)
    titles = [task.title for task in sorted_tasks]
    assert titles == ["Task A", "Task B", "Task C"]

    # Sort by title (descending)
    sorted_tasks = service.sort_tasks(sort_by="title", ascending=False)
    titles = [task.title for task in sorted_tasks]
    assert titles == ["Task C", "Task B", "Task A"]

    # Sort by priority (ascending) - High, Medium, Low
    sorted_tasks = service.sort_tasks(sort_by="priority", ascending=True)
    priorities = [task.priority for task in sorted_tasks]
    assert priorities == ["Low", "Medium", "High"]

    # Sort by due date (ascending)
    sorted_tasks = service.sort_tasks(sort_by="due_date", ascending=True)
    dates = [task.due_date for task in sorted_tasks]
    # Check that dates are in ascending order
    for i in range(1, len(dates)):
        assert dates[i-1] <= dates[i]


def test_recurring_task_completion():
    """Test that completing a recurring task creates a new instance"""
    test_file = get_unique_test_file()
    service = TaskService(test_file)

    # Create a recurring task
    due_date = datetime(2023, 12, 25)
    recurring_task = service.create_task(
        title="Daily Task",
        recurring="Daily",
        due_date=due_date
    )

    original_task_count = len(service.tasks)

    # Complete the recurring task
    completed_task = service.toggle_completion(recurring_task.id)
    assert completed_task is not None
    assert completed_task.completed == True

    # Check that a new instance was created
    new_task_count = len(service.tasks)
    assert new_task_count == original_task_count + 1

    # Find the new task (it should be the one with the highest ID)
    new_task = service.get_task_by_id(recurring_task.id + 1)
    assert new_task is not None
    assert new_task.title == "Daily Task"
    assert new_task.completed == False  # New instance should not be completed
    assert new_task.recurring == "Daily"
    # The new task should have an updated due date (fix the error)
    expected_new_due_date = due_date + timedelta(days=1)  # Daily recurring adds 1 day
    assert new_task.due_date.date() == expected_new_due_date.date()  # Compare just the date part