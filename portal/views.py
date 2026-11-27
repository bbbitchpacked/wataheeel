from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ApplicationForm, LoginForm, RegistrationForm, ReviewForm, StatusForm
from .models import Application


SORT_OPTIONS = {
    'created_at': 'created_at',
    'start_date': 'start_date',
    'status': 'status',
    'user': 'user__full_name',
}


def staff_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, 'Войдите под логином Admin26, чтобы открыть панель управления.')
            return redirect(f'{reverse("login")}?next={request.get_full_path()}')
        if not request.user.is_staff:
            messages.error(request, 'Недостаточно прав для просмотра панели администратора.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)

    return wrapped


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация завершена. Добро пожаловать на портал!')
            return redirect('dashboard')
        messages.error(request, 'Проверьте данные формы: есть ошибки заполнения.')
    else:
        form = RegistrationForm()
    return render(request, 'portal/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'С возвращением, {user.full_name}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            return redirect(next_url or 'dashboard')
        messages.error(request, 'Не удалось войти. Проверьте логин и пароль.')
    else:
        form = LoginForm(request)
    return render(request, 'portal/login.html', {'form': form, 'next': request.GET.get('next', '')})


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'Вы вышли из личного кабинета.')
    return redirect('login')


@login_required
def dashboard(request):
    applications = request.user.applications.select_related('user').prefetch_related('review')
    review_form = ReviewForm()

    if request.method == 'POST':
        application = request.user.applications.filter(
            pk=request.POST.get('application_id'),
            status='completed',
        ).first()
        if application is None:
            messages.error(request, 'Отзыв можно оставить только после завершения обучения.')
            return redirect('dashboard')
        if hasattr(application, 'review'):
            messages.error(request, 'Отзыв на эту заявку уже оставлен.')
        else:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.application = application
                review.user = request.user
                review.save()
                messages.success(request, 'Спасибо! Ваш отзыв опубликован.')
                return redirect('dashboard')
            messages.error(request, 'Не удалось сохранить отзыв. Проверьте оценку и текст.')
        return redirect('dashboard')

    return render(
        request,
        'portal/dashboard.html',
        {
            'applications': applications,
            'review_form': review_form,
        },
    )


@login_required
def apply(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, 'Заявка отправлена на согласование администратору.')
            return redirect('dashboard')
        messages.error(request, 'Проверьте данные заявки: есть ошибки заполнения.')
    else:
        form = ApplicationForm()
    return render(request, 'portal/apply.html', {'form': form})


@staff_required
def admin_panel(request):
    if request.method == 'POST':
        form = StatusForm(request.POST)
        application = get_object_or_404(Application, pk=request.POST.get('application_id'))
        if form.is_valid():
            previous = application.get_status_display_value()
            application.status = form.cleaned_data['status']
            application.save(update_fields=['status', 'updated_at'])
            messages.success(
                request,
                f'Заявка №{application.pk}: статус изменён с «{previous}» на «{application.get_status_display_value()}».',
            )
        else:
            messages.error(request, 'Не удалось изменить статус заявки.')
        return redirect(request.get_full_path())

    status = request.GET.get('status', '')
    transport = request.GET.get('transport', '')
    search = request.GET.get('search', '').strip()
    sort = request.GET.get('sort', 'created_at')
    direction = request.GET.get('dir', 'desc')

    if status not in dict(Application.STATUS_CHOICES):
        status = ''
    if transport not in dict(Application.TRANSPORT_CHOICES):
        transport = ''
    if sort not in SORT_OPTIONS:
        sort = 'created_at'
    if direction not in ('asc', 'desc'):
        direction = 'desc'

    order_field = SORT_OPTIONS[sort]
    if direction == 'desc':
        order_field = f'-{order_field}'

    applications = Application.objects.select_related('user').prefetch_related('review').order_by(order_field, '-pk')

    if status:
        applications = applications.filter(status=status)
    if transport:
        applications = applications.filter(transport=transport)
    if search:
        query = Q(user__username__icontains=search) | Q(user__full_name__icontains=search) | Q(user__email__icontains=search)
        if search.isdigit():
            query |= Q(pk=int(search))
        applications = applications.filter(query)

    paginator = Paginator(applications, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    status_counts = {
        key: Application.objects.filter(status=key).count()
        for key, _label in Application.STATUS_CHOICES
    }
    sort_dirs = {
        key: ('asc' if sort == key and direction == 'desc' else 'desc')
        for key in SORT_OPTIONS
    }

    return render(
        request,
        'portal/admin_panel.html',
        {
            'page_obj': page_obj,
            'status': status,
            'transport': transport,
            'search': search,
            'sort': sort,
            'direction': direction,
            'status_choices': Application.STATUS_CHOICES,
            'transport_choices': Application.TRANSPORT_CHOICES,
            'status_form': StatusForm(),
            'status_counts': status_counts,
            'sort_dirs': sort_dirs,
            'total_count': paginator.count,
        },
    )


def er_diagram(request):
    return render(request, 'portal/er.html')
