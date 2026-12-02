"""Views for account management and the personalized task dashboard."""

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from tasks.models import Task

from .forms import (
    CustomPasswordChangeForm,
    ProfileUpdateForm,
    UserLoginForm,
    UserRegistrationForm,
)
from .models import Profile


def register(request):
    """Create a user account and its profile."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.save()
            Profile.objects.create(
                user=user,
                phone=form.cleaned_data.get('phone', ''),
                address=form.cleaned_data.get('address', ''),
            )
            messages.success(
                request,
                f"Account created for {user.username}! You can now log in.",
            )
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    """Authenticate a user."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                messages.success(
                    request,
                    f"Welcome back, {user.get_full_name() or user.username}!",
                )
                next_url = request.GET.get('next')
                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)
                return redirect('accounts:dashboard')
            messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    """Sign out the current user."""
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('accounts:login')


@login_required
def task_dashboard(request):
    """Show task totals and recent tasks for the signed-in user."""
    tasks = Task.objects.filter(owner=request.user)
    today = timezone.localdate()
    context = {
        'total_tasks': tasks.count(),
        'todo_tasks': tasks.filter(status=Task.Status.TODO).count(),
        'in_progress_tasks': tasks.filter(status=Task.Status.IN_PROGRESS).count(),
        'completed_tasks': tasks.filter(status=Task.Status.DONE).count(),
        'overdue_tasks': tasks.filter(
            due_date__lt=today,
        ).exclude(status=Task.Status.DONE).count(),
        'recent_tasks': tasks.order_by('-updated_at')[:5],
    }
    return render(request, 'dashboard/task_dashboard.html', context)


@login_required
def profile_view(request):
    """View the current user's account profile."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {
        'profile': profile,
    })


@login_required
def profile_update(request):
    """Update the current user's account profile."""
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile,
            user=request.user,
        )
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=profile, user=request.user)

    return render(request, 'accounts/profile_update.html', {
        'form': form,
    })


@login_required
def change_password(request):
    """Change the current user's password."""
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password changed successfully!")
            return redirect('accounts:profile')
    else:
        form = CustomPasswordChangeForm(request.user)

    return render(request, 'accounts/change_password.html', {
        'form': form,
    })
