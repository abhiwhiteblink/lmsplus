import json


def _setup(client, auth_headers):
    """Create an enterprise and return its ID."""
    resp = client.post('/api/enterprises',
                       data=json.dumps({'name': 'Test Corp', 'contact_email': 'test@corp.com'}),
                       content_type='application/json', headers=auth_headers)
    return resp.get_json()['id']


def test_create_session_api(client, auth_headers):
    eid = _setup(client, auth_headers)
    response = client.post('/api/sessions',
                           data=json.dumps({
                               'enterprise_id': eid,
                               'title': 'AI Workshop',
                               'scheduled_date': '2026-03-01',
                               'topic_tags': ['ai', 'llm'],
                           }),
                           content_type='application/json', headers=auth_headers)
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == 'AI Workshop'
    assert data['status'] == 'scheduled'


def test_list_sessions_api(client, auth_headers):
    eid = _setup(client, auth_headers)
    client.post('/api/sessions',
                data=json.dumps({'enterprise_id': eid, 'title': 'S1', 'scheduled_date': '2026-03-01'}),
                content_type='application/json', headers=auth_headers)
    client.post('/api/sessions',
                data=json.dumps({'enterprise_id': eid, 'title': 'S2', 'scheduled_date': '2026-03-02'}),
                content_type='application/json', headers=auth_headers)
    response = client.get('/api/sessions', headers=auth_headers)
    assert response.status_code == 200
    assert len(response.get_json()) == 2


def test_assign_employees_api(client, auth_headers):
    eid = _setup(client, auth_headers)
    sess = client.post('/api/sessions',
                       data=json.dumps({'enterprise_id': eid, 'title': 'S1', 'scheduled_date': '2026-03-01'}),
                       content_type='application/json', headers=auth_headers)
    sid = sess.get_json()['id']

    emp = client.post('/api/employees',
                      data=json.dumps({'enterprise_id': eid, 'first_name': 'A', 'last_name': 'B', 'email': 'a@b.com'}),
                      content_type='application/json', headers=auth_headers)
    emp_id = emp.get_json()['id']

    response = client.post(f'/api/sessions/{sid}/assign',
                           data=json.dumps({'employee_ids': [emp_id]}),
                           content_type='application/json', headers=auth_headers)
    assert response.status_code == 200
    assert emp_id in response.get_json()['assigned_employee_ids']


def test_update_session_api(client, auth_headers):
    eid = _setup(client, auth_headers)
    create = client.post('/api/sessions',
                         data=json.dumps({'enterprise_id': eid, 'title': 'Old', 'scheduled_date': '2026-03-01'}),
                         content_type='application/json', headers=auth_headers)
    sid = create.get_json()['id']
    response = client.put(f'/api/sessions/{sid}',
                          data=json.dumps({'title': 'Updated', 'status': 'completed'}),
                          content_type='application/json', headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()['title'] == 'Updated'
    assert response.get_json()['status'] == 'completed'


def test_delete_session_api(client, auth_headers):
    eid = _setup(client, auth_headers)
    create = client.post('/api/sessions',
                         data=json.dumps({'enterprise_id': eid, 'title': 'Del', 'scheduled_date': '2026-03-01'}),
                         content_type='application/json', headers=auth_headers)
    sid = create.get_json()['id']
    response = client.delete(f'/api/sessions/{sid}', headers=auth_headers)
    assert response.status_code == 200
