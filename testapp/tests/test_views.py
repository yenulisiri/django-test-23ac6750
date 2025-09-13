from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import time

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
        self.client.force_authenticate(user=self.user)

    def test_get_endpoint(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_post_add(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)
        self.assertEqual(response.data['message'], '10.0 + 5.0 = 15.0')
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_subtract(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(response.data['message'], '10.0 - 5.0 = 5.0')
        self.assertEqual(Calculation.objects.count(), 1)
    
    def test_post_multiply(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 50.0)
        self.assertEqual(response.data['message'], '10.0 * 5.0 = 50.0')
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_divide(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.0)
        self.assertEqual(response.data['message'], '10.0 / 5.0 = 2.0')
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_divide_by_zero(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Division by zero')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_clear(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        self.client.post(self.calculate_url, data)

        data = {'operation': 'clear'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 0.0)
        self.assertEqual(response.data['message'], 'Calculator cleared')

    def test_post_invalid_operation(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'invalid'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operation')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_missing_parameters(self):
        data = {'num1': 10.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing parameters')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_invalid_number_format(self):
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid number format')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_recent_calculations(self):
        Calculation.objects.create(num1=1.0, num2=2.0, operation='+', result=3.0)
        Calculation.objects.create(num1=4.0, num2=2.0, operation='-', result=2.0)
        Calculation.objects.create(num1=5.0, num2=2.0, operation='*', result=10.0)
        Calculation.objects.create(num1=6.0, num2=2.0, operation='/', result=3.0)
        Calculation.objects.create(num1=7.0, num2=2.0, operation='+', result=9.0)
        Calculation.objects.create(num1=8.0, num2=2.0, operation='-', result=6.0) # Extra one

        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['recent_calculations']), 5) # Only last 5
        
    def test_floating_point_precision(self):
        data = {'num1': 1.0, 'num2': 3.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 1.0/3.0)
        self.assertEqual(Calculation.objects.count(), 1)

    def test_response_time(self):
        start_time = time.time()
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        self.client.post(self.calculate_url, data)
        end_time = time.time()
        response_time = end_time - start_time
        self.assertLess(response_time, 1)

    def test_current_result_persistence(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 15.0)

        data = {'num1': 5.0, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 10.0) #It's being overriden now...