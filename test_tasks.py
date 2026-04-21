import os
import tempfile
import pytest
from models import Task, Priority
from storage import TaskStore


@pytest.fixture
def store(tmp_path):
    return TaskStore(str(tmp_path / "test.db"))


def test_add_and_get(store):
    task = Task(title="Buy milk")
    store.add(task)
    fetched = store.get(task.id)
    assert fetched is not None
    assert fetched.title == "Buy milk"
    assert fetched.priority == Priority.MEDIUM


def test_add_high_priority(store):
    task = Task(title="Fix prod outage", priority=Priority.HIGH)
    store.add(task)
    fetched = store.get(task.id)
    assert fetched.priority == Priority.HIGH


def test_list_all(store):
    store.add(Task(title="A"))
    store.add(Task(title="B"))
    assert len(store.list_all()) == 2


def test_list_filter_by_priority(store):
    store.add(Task(title="High", priority=Priority.HIGH))
    store.add(Task(title="Low", priority=Priority.LOW))
    high = store.list_all(priority=Priority.HIGH)
    assert len(high) == 1
    assert high[0].title == "High"


def test_mark_done(store):
    task = Task(title="Do laundry")
    store.add(task)
    task.done = True
    store.update(task)
    assert store.get(task.id).done is True


def test_delete(store):
    task = Task(title="Temporary")
    store.add(task)
    store.delete(task.id)
    assert store.get(task.id) is None


def test_delete_missing_raises(store):
    with pytest.raises(KeyError):
        store.delete("nonexistent")
