import json


def _create_enterprise(client, auth_headers):
    resp = client.post('/api/enterprises',
                       data=json.dumps({'name': 'Test Corp', 'contact_email': 'test@corp.com'}),
                       content_type='application/json', headers=auth_headers)
    return resp.get_json()['id']


def test_create_employee_api(client, auth_headers):
    eid = _create_enterprise(client, auth_headers)
    response = client.post('/api/employees',
                           data=json.dumps({
                               'enterprise_id': eid,
                               'first_name': 'Jane',
                               'last_name': 'Doe',
                               'email': 'jane@corp.com',
                               'role_title': 'Engineer',
                               'skills': ['python'],
                           }),
                           content_type='application/json', headers=auth_headers)
    assert response.status_code == 201
    data = response.get_json()
    assert data['first_name'] == 'Jane'
    assert data['enterprise_id'] == eid


def test_list_employees_api(client, auth_headers):
    eid = _create_enterprise(client, auth_headers)
    client.post('/api/employees',
                data=json.dumps({'enterprise_id': eid, 'first_name': 'A', 'last_name': 'B', 'email': 'a@b.com'}),
                content_type='application/json', headers=auth_headers)
    response = client.get('/api/employees', headers=auth_headers)
    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_list_employees_by_enterprise(client, auth_headers):
    eid1 = _create_enterprise(client, auth_headers)
    resp2 = client.post('/api/enterprises',
                        data=json.dumps({'name': 'Other Corp', 'contact_email': 'other@corp.com'}),
                        content_type='application/json', headers=auth_headers)
    eid2 = resp2.get_json()['id']

    client.post('/api/employees',
                data=json.dumps({'enterprise_id': eid1, 'first_name': 'A', 'last_name': 'B', 'email': 'a@b.com'}),
                content_type='application/json', headers=auth_headers)
    client.post('/api/employees',
                data=json.dumps({'enterprise_id': eid2, 'first_name': 'C', 'last_name': 'D', 'email': 'c@d.com'}),
                content_type='application/json', headers=auth_headers)

    response = client.get(f'/api/employees?enterprise_id={eid1}', headers=auth_headers)
    assert len(response.get_json()) == 1
    assert response.get_json()[0]['first_name'] == 'A'


def test_update_employee_api(client, auth_headers):
    eid = _create_enterprise(client, auth_headers)
    create = client.post('/api/employees',
                         data=json.dumps({'enterprise_id': eid, 'first_name': 'Old', 'last_name': 'Name', 'email': 'o@n.com'}),
                         content_type='application/json', headers=auth_headers)
    emp_id = create.get_json()['id']
    response = client.put(f'/api/employees/{emp_id}',
                          data=json.dumps({'first_name': 'New'}),
                          content_type='application/json', headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()['first_name'] == 'New'


def test_delete_employee_api(client, auth_headers):
    eid = _create_enterprise(client, auth_headers)
    create = client.post('/api/employees',
                         data=json.dumps({'enterprise_id': eid, 'first_name': 'Del', 'last_name': 'Me', 'email': 'd@m.com'}),
                         content_type='application/json', headers=auth_headers)
    emp_id = create.get_json()['id']
    response = client.delete(f'/api/employees/{emp_id}', headers=auth_headers)
    assert response.status_code == 200
    response = client.get(f'/api/employees/{emp_id}', headers=auth_headers)
    assert response.status_code == 404
