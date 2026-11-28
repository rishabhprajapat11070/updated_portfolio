
import os
import json
import secrets

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import get_user_model


@csrf_exempt
def reset_admin_password(request):

    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    token = request.headers.get("X-Admin-Reset-Token", "")
    expected_token = os.environ.get("ADMIN_RESET_TOKEN", "")

    if not expected_token or not secrets.compare_digest(
        token, expected_token
    ):
        return JsonResponse({"error": "Unauthorized"}, status=403)

    try:
        data = json.loads(request.body)
        new_password = data.get("password", "")

        if len(new_password) < 12:
            return JsonResponse(
                {"error": "Password must be at least 12 characters"},
                status=400
            )

        User = get_user_model()
        user = User.objects.get(username="rishabhprajapat")
        user.set_password(new_password)
        user.save()

        return JsonResponse({"message": "Password reset successful"})

    except User.DoesNotExist:
        return JsonResponse({"error": "Admin user not found"}, status=404)

    except (ValueError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid request"}, status=400)
