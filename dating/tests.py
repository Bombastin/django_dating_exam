import shutil
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from .models import ContactRequest, Interaction, ProfilePhoto, ProfileView

User = get_user_model()


class DatingAPITests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username="user1@example.com",
            email="user1@example.com",
            password="testpass123",
            full_name="Иван Петров",
            gender=User.Gender.MALE,
            age=30,
            city="Almaty",
            hobbies="Музыка, кино",
            relationship_status=User.RelationshipStatus.SEARCHING,
            privacy_status=User.PrivacyStatus.OPEN,
        )
        self.user2 = User.objects.create_user(
            username="user2@example.com",
            email="user2@example.com",
            password="testpass123",
            full_name="Мария Иванова",
            gender=User.Gender.FEMALE,
            age=27,
            city="Almaty",
            hobbies="Книги, спорт",
            relationship_status=User.RelationshipStatus.SEARCHING,
            privacy_status=User.PrivacyStatus.OPEN,
        )
        self.user3 = User.objects.create_user(
            username="user3@example.com",
            email="user3@example.com",
            password="testpass123",
            full_name="Анна Смирнова",
            gender=User.Gender.FEMALE,
            age=25,
            city="Astana",
            hobbies="Путешествия",
            relationship_status=User.RelationshipStatus.OPEN,
            privacy_status=User.PrivacyStatus.OPEN,
        )

    def test_user_can_register_with_email(self):
        payload = {
            "email": "newuser@example.com",
            "password": "testpass123",
            "full_name": "Новый Пользователь",
            "gender": User.Gender.MALE,
            "age": 28,
            "city": "Almaty",
            "hobbies": "Фильмы",
            "relationship_status": User.RelationshipStatus.SEARCHING,
            "privacy_status": User.PrivacyStatus.OPEN,
        }

        response = self.client.post("/api/register/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="newuser@example.com").exists())

    def test_authenticated_user_can_like_profile(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "to_user": self.user2.id,
            "interaction_type": Interaction.InteractionType.LIKE,
        }

        response = self.client.post("/api/interactions/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Interaction.objects.filter(
                from_user=self.user1,
                to_user=self.user2,
                interaction_type=Interaction.InteractionType.LIKE,
            ).exists()
        )

        self.user2.refresh_from_db()
        self.assertEqual(self.user2.likes_count, 1)

    def test_authenticated_user_can_dislike_profile(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "to_user": self.user2.id,
            "interaction_type": Interaction.InteractionType.DISLIKE,
        }

        response = self.client.post("/api/interactions/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Interaction.objects.filter(
                from_user=self.user1,
                to_user=self.user2,
                interaction_type=Interaction.InteractionType.DISLIKE,
            ).exists()
        )

    def test_user_cannot_like_himself(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "to_user": self.user1.id,
            "interaction_type": Interaction.InteractionType.LIKE,
        }

        response = self.client.post("/api/interactions/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_liked_profiles_endpoint_returns_liked_users(self):
        self.client.force_authenticate(user=self.user1)

        Interaction.objects.create(
            from_user=self.user1,
            to_user=self.user2,
            interaction_type=Interaction.InteractionType.LIKE,
        )

        response = self.client.get("/api/liked-profiles/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["email"],
            self.user2.email,
        )

    def test_disliked_profiles_endpoint_returns_disliked_users(self):
        self.client.force_authenticate(user=self.user1)

        Interaction.objects.create(
            from_user=self.user1,
            to_user=self.user3,
            interaction_type=Interaction.InteractionType.DISLIKE,
        )

        response = self.client.get("/api/disliked-profiles/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["email"],
            self.user3.email,
        )

    def test_random_profile_creates_view_history(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.get("/api/profiles/random/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(ProfileView.objects.filter(viewer=self.user1).exists())

    def test_contact_request_requires_mutual_like(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "to_user": self.user2.id,
            "message": "Привет! Давай обменяемся контактами?",
        }

        response = self.client.post(
            "/api/contact-requests/",
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_contact_request_can_be_created_after_mutual_like(self):
        self.client.force_authenticate(user=self.user1)

        Interaction.objects.create(
            from_user=self.user1,
            to_user=self.user2,
            interaction_type=Interaction.InteractionType.LIKE,
        )
        Interaction.objects.create(
            from_user=self.user2,
            to_user=self.user1,
            interaction_type=Interaction.InteractionType.LIKE,
        )

        payload = {
            "to_user": self.user2.id,
            "message": "Привет! Давай обменяемся контактами?",
        }

        response = self.client.post(
            "/api/contact-requests/",
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            ContactRequest.objects.filter(
                from_user=self.user1,
                to_user=self.user2,
            ).exists()
        )


class ProfilePhotoFileTests(APITestCase):
    def setUp(self):
        self.temp_media_root = tempfile.mkdtemp()
        self.user = User.objects.create_user(
            username="photo@example.com",
            email="photo@example.com",
            password="testpass123",
            full_name="Фото Пользователь",
            gender=User.Gender.MALE,
            age=30,
            city="Almaty",
            hobbies="Фото",
            relationship_status=User.RelationshipStatus.SEARCHING,
            privacy_status=User.PrivacyStatus.OPEN,
        )

    def tearDown(self):
        shutil.rmtree(self.temp_media_root, ignore_errors=True)

    def test_photo_file_is_deleted_after_profile_photo_delete(self):
        with override_settings(MEDIA_ROOT=self.temp_media_root):
            uploaded_file = SimpleUploadedFile(
                "avatar.jpg",
                b"test image content",
                content_type="image/jpeg",
            )

            photo = ProfilePhoto.objects.create(
                user=self.user,
                image=uploaded_file,
                is_main=True,
            )

            image_path = Path(photo.image.path)
            self.assertTrue(image_path.exists())

            photo.delete()

            self.assertFalse(image_path.exists())
