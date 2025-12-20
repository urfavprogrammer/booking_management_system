import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

@pytest.fixture
def client():
    return APIClient()

@pytest.mark.django_db
def test_user_registration(client):
    data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpass123',
        'password_confirm': 'testpass123',
        'phone': '1234567890'
    }
    response = client.post('/api/accounts/users/register/', data)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data['username'] == 'testuser'
