from django.contrib.auth.models import User
from django.test import TestCase, Client
from django.urls import reverse
from .models import Author, Book
# Create your tests here.


class BookModelTest(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name='Пушкин')
        self.book = Book.objects.create(
            title='Евгений Онегин',
            author=self.author,
            year=1833,
        )

    def test_str_returns_title(self):
        self.assertEqual(str(self.book), 'Евгений Онегин')

    def test_book_has_author(self):
        self.assertEqual(self.book.author.name, 'Пушкин')


class BookListTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.author = Author.objects.create(name='Пушкин')
        self.book = Book.objects.create(
            title='Евгений Онегин',
            author=self.author,
            year=1833,
        )

    def test_list_page_returns_200(self):
        response = self.client.get(reverse('book_list'))
        self.assertEqual(response.status_code, 200)

    def test_book_in_context(self):
        response = self.client.get(reverse('book_list'))
        self.assertIn(self.book, response.context['page_obj'])


class BookCreateTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.author = Author.objects.create(name='Пушкин')
        self.user = User.objects.create_user(
            username='testuser', password='testpass123'
        )

    def test_create_book_post(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('book_create'), {
            'title': 'Новая книга',
            'author': self.author.pk,
            'year': 2020,
        })
        self.assertEqual(response.status_code, 302)  # redirect
        self.assertTrue(Book.objects.filter(title='Новая книга').exists())

    def test_create_book_requires_login(self):
        response = self.client.get(reverse('book_create'))
        self.assertEqual(response.status_code, 302)


class BookPermissionsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.author = Author.objects.create(name='Пушкин')
        self.owner = User.objects.create_user(
            username='owner', password='testpass123'
        )
        self.other = User.objects.create_user(
            username='other', password='testpass123'
        )
        self.book = Book.objects.create(
            title='Евгений Онегин',
            author=self.author,
            year=1833,
            created_by=self.owner,
        )

    def test_owner_can_edit(self):
        self.client.login(username='owner', password='testpass123')
        response = self.client.get(reverse('book_edit', args=[self.book.pk]))
        self.assertEqual(response.status_code, 200)

    def test_other_cannot_edit(self):
        self.client.login(username='other', password='testpass123')
        response = self.client.get(reverse('book_edit', args=[self.book.pk]))
        self.assertEqual(response.status_code, 403)

    def test_other_cannot_delete(self):
        self.client.login(username='other', password='testpass123')
        response = self.client.get(reverse('book_delete', args=[self.book.pk]))
        self.assertEqual(response.status_code, 403)


class BookDetailTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_detail_404(self):
        response = self.client.get(reverse('book_detail', args=[404]))
        self.assertEqual(response.status_code, 404)
