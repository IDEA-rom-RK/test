
import uuid
from urllib.parse import quote

import httpx
from PIL import Image
from django.conf import settings


def get_storage_url():
    return f"{settings.SUPABASE_URL.rstrip('/')}/storage/v1"


def get_storage_headers(content_type=None):
    headers = {
        "apikey": settings.SUPABASE_SECRET_KEY,
    }

    if content_type:
        headers["Content-Type"] = content_type

    return headers


def upload_avatar(image_file, user_id):
    # Ограничиваем размер файла до 5 МБ
    if image_file.size > 5 * 1024 * 1024:
        raise ValueError("Размер изображения не должен превышать 5 МБ.")

    # Проверяем изображение
    try:
        image = Image.open(image_file)
        image.verify()
        image_format = image.format
    except Exception:
        raise ValueError("Выбранный файл не является корректным изображением.")
    finally:
        image_file.seek(0)

    formats = {
        "JPEG": ("jpg", "image/jpeg"),
        "PNG": ("png", "image/png"),
        "WEBP": ("webp", "image/webp"),
    }

    if image_format not in formats:
        raise ValueError("Разрешены только JPG, PNG и WEBP.")

    extension, content_type = formats[image_format]

    file_path = f"{user_id}/{uuid.uuid4().hex}.{extension}"

    bucket = quote(settings.SUPABASE_STORAGE_BUCKET, safe="")
    encoded_path = quote(file_path, safe="/")

    url = (
        f"{get_storage_url()}/object/"
        f"{bucket}/{encoded_path}"
    )

    response = httpx.post(
        url,
        headers={
            **get_storage_headers(content_type),
            "x-upsert": "false",
        },
        content=image_file.read(),
        timeout=30,
    )

    if response.is_error:
        try:
            error_details = response.json()
        except ValueError:
            error_details = response.text[:1000]

        raise RuntimeError(
            f"Supabase Storage upload failed: "
            f"HTTP {response.status_code}: {error_details}"
        )

        return file_path


def get_avatar_url(file_path):
    if not file_path:
        return None

    bucket = quote(settings.SUPABASE_STORAGE_BUCKET, safe="")
    encoded_path = quote(file_path, safe="/")

    url = (
        f"{get_storage_url()}/object/sign/"
        f"{bucket}/{encoded_path}"
    )

    response = httpx.post(
        url,
        headers=get_storage_headers("application/json"),
        json={"expiresIn": 3600},
        timeout=30,
    )

    response.raise_for_status()

    signed_url = response.json().get("signedURL")

    if not signed_url:
        raise ValueError("Supabase не вернул ссылку на изображение.")

    if signed_url.startswith("http"):
        return signed_url

    if signed_url.startswith("/storage/v1/"):
        return f"{settings.SUPABASE_URL.rstrip('/')}{signed_url}"

    return f"{get_storage_url()}/{signed_url.lstrip('/')}"
