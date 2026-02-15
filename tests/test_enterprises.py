import json


def test_create_enterprise_api(client, auth_headers):
    response = client.post('/api/enterprises',
                           data=json.dumps({'name': 'Test Corp', 'contact_email': 'test@corp.com', 'plan': 'premium'}),
                           content_type='application/json',
                           headers=auth_headers)
    assert response.status_code == 201
    data = response.get_json()
    assert data['name'] == 'Test Corp'
    assert data['plan'] == 'premium'
    assert data['id']


def test_create_enterprise_missing_fields(client, auth_headers):
    response = client.post('/api/enterprises',
                           data=json.dumps({'name': ''}),
                           content_type='application/json',
                           headers=auth_headers)
    assert response.status_code == 400


def test_list_enterprises_api(client, auth_headers):
    client.post('/api/enterprises',
                data=json.dumps({'name': 'Corp A', 'contact_email': 'a@corp.com'}),
                content_type='application/json', headers=auth_headers)
    client.post('/api/enterprises',
                data=json.dumps({'name': 'Corp B', 'contact_email': 'b@corp.com'}),
                content_type='application/json', headers=auth_headers)
    response = client.get('/api/enterprises', headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2


def test_get_enterprise_api(client, auth_headers):
    create = client.post('/api/enterprises',
                         data=json.dumps({'name': 'Test Corp', 'contact_email': 'test@corp.com'}),
                         content_type='application/json', headers=auth_headers)
    eid = create.get_json()['id']
    response = client.get(f'/api/enterprises/{eid}', headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()['name'] == 'Test Corp'


def test_update_enterprise_api(client, auth_headers):
    create = client.post('/api/enterprises',
                         data=json.dumps({'name': 'Old Name', 'contact_email': 'old@corp.com'}),
                         content_type='application/json', headers=auth_headers)
    eid = create.get_json()['id']
    response = client.put(f'/api/enterprises/{eid}',
                          data=json.dumps({'name': 'New Name'}),
                          content_type='application/json', headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()['name'] == 'New Name'


def test_delete_enterprise_api(client, auth_headers):
    create = client.post('/api/enterprises',
                         data=json.dumps({'name': 'Del Corp', 'contact_email': 'del@corp.com'}),
                         content_type='application/json', headers=auth_headers)
    eid = create.get_json()['id']
    response = client.delete(f'/api/enterprises/{eid}', headers=auth_headers)
    assert response.status_code == 200
    response = client.get(f'/api/enterprises/{eid}', headers=auth_headers)
    assert response.status_code == 404


def test_enterprise_unauthorized(client):
    response = client.get('/api/enterprises')
    assert response.status_code == 401
