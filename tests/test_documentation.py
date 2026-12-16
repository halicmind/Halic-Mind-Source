from tests.test_auth import verified_token


def test_docs_and_swagger_bearer(auth_app):
    client = auth_app.client
    for path, title in [('/docs','SwaggerUIBundle'),('/redoc','redoc'),('/docs/oauth2-redirect','swaggerUIRedirectOauth2')]:
        assert title in client.get(path).text
    schema = client.get('/openapi.json').json()
    assert schema['components']['securitySchemes']['OAuth2PasswordBearer']['flows']['password']['tokenUrl'] == 'api/v1/auth/login'
    assignments = '/api/v1/assignments'
    assert '401' in schema['paths'][assignments]['get']['responses']
    assert client.get(assignments).status_code == 401
    token = verified_token(auth_app)
    assert client.get(assignments,headers={'Authorization': f'Bearer {token}'}).status_code == 200
    assert client.get(assignments,headers={'Authorization':'Bearer invalid'}).status_code == 401
    assert client.get('/api/v1/catalog/courses?limit=0').status_code == 422
