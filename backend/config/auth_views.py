import json
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect
from django.views.decorators.http import require_GET, require_POST
from crm.models import Profile

@require_GET
@ensure_csrf_cookie
def csrf_cookie(request):
    return JsonResponse({'detail': 'CSRF cookie set'})

@require_POST
@csrf_protect
def login_view(request):
    try:
        payload = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Некорректный запрос'}, status=400)
    user = authenticate(request, username=payload.get('username', ''), password=payload.get('password', ''))
    if user is None:
        return JsonResponse({'error': 'Неверный логин или пароль'}, status=400)
    login(request, user)
    profile, _ = Profile.objects.get_or_create(user=user)
    return JsonResponse({'id': user.id, 'username': user.get_username(), 'profile': {'role': profile.role, 'timezone': profile.timezone}})

@require_POST
@csrf_protect
def logout_view(request):
    logout(request)
    return JsonResponse({'detail': 'Вы вышли из аккаунта'})

@require_GET
def me_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({'detail': 'Authentication credentials were not provided.'}, status=401)
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return JsonResponse({'id': request.user.id, 'username': request.user.get_username(), 'profile': {'role': profile.role, 'timezone': profile.timezone}})


@require_POST
@csrf_protect
def update_role_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({'detail': 'Требуется вход'}, status=401)
    try:
        payload = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Некорректный запрос'}, status=400)
    role = payload.get('role')
    if role not in Profile.Role.values:
        return JsonResponse({'error': 'Недопустимый режим'}, status=400)
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.role = role
    profile.save(update_fields=['role'])
    return JsonResponse({'role': profile.role, 'timezone': profile.timezone})
