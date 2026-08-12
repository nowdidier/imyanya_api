from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from helpers.cloudinary_service import CloudinaryService

MAX_IMAGE_SIZE = 8 * 1024 * 1024
ALLOWED_CONTENT_TYPES = (
    'image/jpeg',
    'image/png',
    'image/gif',
    'image/webp',
    'image/svg+xml',
)


@csrf_exempt
@require_POST
def editor_image_upload(request):
    uploaded_file = request.FILES.get('upload')
    if uploaded_file is None:
        return JsonResponse(
            {'uploaded': 0, 'error': {'message': 'No file uploaded.'}},
            status=400,
        )

    if uploaded_file.size > MAX_IMAGE_SIZE:
        return JsonResponse(
            {'uploaded': 0, 'error': {'message': 'Image is too large (max 8MB).'}}
        )

    content_type = uploaded_file.content_type or ''
    if content_type not in ALLOWED_CONTENT_TYPES:
        return JsonResponse(
            {'uploaded': 0, 'error': {'message': 'Invalid image type.'}}
        )

    result = CloudinaryService.upload_image(
        uploaded_file,
        folder='uploads/editor',
    )
    if result is None or not result.get('secure_url'):
        return JsonResponse(
            {'uploaded': 0, 'error': {'message': 'Upload failed. Please try again.'}}
        )

    return JsonResponse({
        'uploaded': 1,
        'fileName': uploaded_file.name,
        'url': result['secure_url'],
    })