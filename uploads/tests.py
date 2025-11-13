from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Upload
import io
import hashlib

@override_settings(MEDIA_ROOT=str('media_test'))
class UploadTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        from django.contrib.auth.models import User
        self.user = User.objects.create_user(username='tester', password='pass')
        self.upload_url = '/api/uploads/'

    def test_reject_large_file(self):
        big = io.BytesIO(b'a' * (10 * 1024 * 1024 + 1))
        big_file = SimpleUploadedFile("big.jpg", big.read(), content_type="image/jpeg")
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(self.upload_url, {'file': big_file}, format='multipart')
        self.assertEqual(resp.status_code, 400)

    def test_reject_unallowed_extension(self):
        small = io.BytesIO(b'hello')
        bad = SimpleUploadedFile("malware.exe", small.read(), content_type="application/octet-stream")
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(self.upload_url, {'file': bad}, format='multipart')
        self.assertEqual(resp.status_code, 400)

    def test_reject_mime_mismatch(self):
        pdf_bytes = b'%PDF-1.4\n%...\n'
        file = SimpleUploadedFile("wrong.jpg", pdf_bytes, content_type="application/pdf")
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(self.upload_url, {'file': file}, format='multipart')
        self.assertEqual(resp.status_code, 400)

    def test_upload_valid_image_and_sha(self):
        png_header = b'\x89PNG\r\n\x1a\n' + b'\x00' * 100
        f = SimpleUploadedFile("sample.png", png_header, content_type="image/png")
        self.client.force_authenticate(user=self.user)
        resp = self.client.post(self.upload_url, {'file': f}, format='multipart')
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertIn('sha256', data)
        self.assertEqual(len(data['sha256']), 64)
        self.assertTrue(data['is_image'])

        obj = Upload.objects.get(id=data['id'])
        sha = hashlib.sha256(png_header).hexdigest()
        self.assertEqual(obj.sha256, sha)

    def test_pagination_list(self):
        self.client.force_authenticate(user=self.user)
        header = b'\x89PNG\r\n\x1a\n' + b'\x00' * 10
        for i in range(15):
            f = SimpleUploadedFile(f"img{i}.png", header, content_type="image/png")
            r = self.client.post(self.upload_url, {'file': f}, format='multipart')
            self.assertEqual(r.status_code, 201)

        self.client.logout()
        resp = self.client.get(self.upload_url + '?page=1')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('results', data)
        self.assertLessEqual(len(data['results']), 10)  # page size default 10
