import json


def _setup(client, auth_headers):
    """Create enterprise, employee, and session. Return (enterprise_id, employee_id, session_id)."""
    eid_resp = client.post('/api/enterprises',
                           data=json.dumps({'name': 'Test Corp', 'contact_email': 'test@corp.com'}),
                           content_type='application/json', headers=auth_headers)
    eid = eid_resp.get_json()['id']

    emp_resp = client.post('/api/employees',
                           data=json.dumps({'enterprise_id': eid, 'first_name': 'Jane', 'last_name': 'Doe', 'email': 'j@d.com'}),
                           content_type='application/json', headers=auth_headers)
    emp_id = emp_resp.get_json()['id']

    sess_resp = client.post('/api/sessions',
                            data=json.dumps({'enterprise_id': eid, 'title': 'Workshop', 'scheduled_date': '2026-03-01'}),
                            content_type='application/json', headers=auth_headers)
    sid = sess_resp.get_json()['id']

    # Assign employee
    client.post(f'/api/sessions/{sid}/assign',
                data=json.dumps({'employee_ids': [emp_id]}),
                content_type='application/json', headers=auth_headers)

    return eid, emp_id, sid


def test_create_progress_api(client, auth_headers):
    eid, emp_id, sid = _setup(client, auth_headers)
    response = client.post('/api/progress',
                           data=json.dumps({
                               'session_id': sid,
                               'employee_id': emp_id,
                               'enterprise_id': eid,
                               'attendance': 'present',
                               'score': 85,
                               'completion_status': 'completed',
                               'feedback': 'Great work',
                               'skill_ratings': {'python': 4},
                           }),
                           content_type='application/json', headers=auth_headers)
    assert response.status_code == 201
    data = response.get_json()
    assert data['attendance'] == 'present'
    assert data['score'] == 85


def test_list_progress_by_employee(client, auth_headers):
    eid, emp_id, sid = _setup(client, auth_headers)
    client.post('/api/progress',
                data=json.dumps({'session_id': sid, 'employee_id': emp_id, 'attendance': 'present'}),
                content_type='application/json', headers=auth_headers)
    response = client.get(f'/api/progress?employee_id={emp_id}', headers=auth_headers)
    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_list_progress_by_session(client, auth_headers):
    eid, emp_id, sid = _setup(client, auth_headers)
    client.post('/api/progress',
                data=json.dumps({'session_id': sid, 'employee_id': emp_id, 'attendance': 'present'}),
                content_type='application/json', headers=auth_headers)
    response = client.get(f'/api/progress?session_id={sid}', headers=auth_headers)
    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_skill_progression_api(client, auth_headers):
    eid, emp_id, sid = _setup(client, auth_headers)
    client.post('/api/progress',
                data=json.dumps({
                    'session_id': sid, 'employee_id': emp_id,
                    'attendance': 'present', 'skill_ratings': {'python': 3},
                }),
                content_type='application/json', headers=auth_headers)
    response = client.get(f'/api/progress/employee/{emp_id}/skills', headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert 'python' in data
    assert data['python'][0]['rating'] == 3


def test_update_progress_api(client, auth_headers):
    eid, emp_id, sid = _setup(client, auth_headers)
    create = client.post('/api/progress',
                         data=json.dumps({'session_id': sid, 'employee_id': emp_id, 'attendance': 'absent'}),
                         content_type='application/json', headers=auth_headers)
    pid = create.get_json()['id']
    response = client.put(f'/api/progress/{pid}',
                          data=json.dumps({'attendance': 'present', 'score': 90}),
                          content_type='application/json', headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()['attendance'] == 'present'
    assert response.get_json()['score'] == 90
