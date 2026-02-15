import os
from app.services.json_store import JsonStore


def test_insert_and_read(tmp_path):
    store = JsonStore(str(tmp_path))
    store.insert('test', {'id': '1', 'name': 'Alice'})
    records = store.read_all('test')
    assert len(records) == 1
    assert records[0]['name'] == 'Alice'


def test_find_by_id(tmp_path):
    store = JsonStore(str(tmp_path))
    store.insert('test', {'id': '1', 'name': 'Alice'})
    store.insert('test', {'id': '2', 'name': 'Bob'})
    record = store.find_by_id('test', '2')
    assert record['name'] == 'Bob'


def test_find_by_id_not_found(tmp_path):
    store = JsonStore(str(tmp_path))
    assert store.find_by_id('test', 'nope') is None


def test_update(tmp_path):
    store = JsonStore(str(tmp_path))
    store.insert('test', {'id': '1', 'name': 'Alice'})
    updated = store.update('test', '1', {'name': 'Alice Updated'})
    assert updated['name'] == 'Alice Updated'
    record = store.find_by_id('test', '1')
    assert record['name'] == 'Alice Updated'


def test_update_not_found(tmp_path):
    store = JsonStore(str(tmp_path))
    assert store.update('test', 'nope', {'name': 'X'}) is None


def test_delete(tmp_path):
    store = JsonStore(str(tmp_path))
    store.insert('test', {'id': '1', 'name': 'Alice'})
    assert store.delete('test', '1') is True
    assert store.find_by_id('test', '1') is None


def test_delete_not_found(tmp_path):
    store = JsonStore(str(tmp_path))
    assert store.delete('test', 'nope') is False


def test_find_by_field(tmp_path):
    store = JsonStore(str(tmp_path))
    store.insert('test', {'id': '1', 'name': 'Alice', 'group': 'a'})
    store.insert('test', {'id': '2', 'name': 'Bob', 'group': 'b'})
    store.insert('test', {'id': '3', 'name': 'Carol', 'group': 'a'})
    results = store.find_by_field('test', 'group', 'a')
    assert len(results) == 2


def test_read_empty_collection(tmp_path):
    store = JsonStore(str(tmp_path))
    assert store.read_all('nonexistent') == []


def test_atomic_write(tmp_path):
    store = JsonStore(str(tmp_path))
    store.insert('test', {'id': '1', 'name': 'Alice'})
    # No .tmp file should remain after write
    assert not (tmp_path / 'test.tmp').exists()
    assert (tmp_path / 'test.json').exists()
