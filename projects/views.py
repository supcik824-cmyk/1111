from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Q
from django.contrib import messages
from .models import Project, ProjectMember, Task, Notification
from .forms import ProjectForm, TaskForm
from django.contrib.auth import login
from .forms import RegisterForm

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Автоматически входим после регистрации
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})
# ГЛАВНАЯ
def home(request):
    if request.user.is_authenticated:
        projects = Project.objects.filter(members__user=request.user)
        tasks = Task.objects.filter(
            Q(assigned_to=request.user) | Q(created_by=request.user)
        ).order_by('-created_at')[:10]
        notifications = Notification.objects.filter(user=request.user, is_read=False)

        context = {
            'projects': projects,
            'tasks': tasks,
            'notifications': notifications,
            'notifications_count': notifications.count(),
        }
    else:
        context = {}
    return render(request, 'home.html', context)


# ПРОЕКТЫ
class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'projects/list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return Project.objects.filter(members__user=self.request.user)


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = 'projects/detail.html'
    context_object_name = 'project'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tasks'] = self.object.tasks.all().order_by('-created_at')
        context['members'] = self.object.members.all()
        context['is_manager'] = self.object.members.filter(
            user=self.request.user, role='manager'
        ).exists()
        return context


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/form.html'

    def form_valid(self, form):
        project = form.save(commit=False)
        project.created_by = self.request.user
        project.save()
        ProjectMember.objects.create(
            project=project,
            user=self.request.user,
            role='manager'
        )
        messages.success(self.request, f'Проект "{project.name}" создан!')
        return redirect('projects:detail', pk=project.pk)

    def get_success_url(self):
        return reverse_lazy('projects:list')


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/form.html'

    def get_queryset(self):
        return Project.objects.filter(members__user=self.request.user, members__role='manager')

    def form_valid(self, form):
        messages.success(self.request, f'Проект "{form.instance.name}" обновлён!')
        return super().form_valid(form)


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = 'projects/delete.html'
    success_url = reverse_lazy('projects:list')

    def get_queryset(self):
        return Project.objects.filter(members__user=self.request.user, members__role='manager')


# ЗАДАЧИ
class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/form.html'

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=kwargs['project_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        return context

    def form_valid(self, form):
        task = form.save(commit=False)
        task.project = self.project
        task.created_by = self.request.user
        task.save()

        # Уведомление для исполнителя
        if task.assigned_to and task.assigned_to != self.request.user:
            Notification.objects.create(
                user=task.assigned_to,
                message=f'Вам назначена задача "{task.title}" в проекте "{self.project.name}"',
                link=f'/tasks/{task.pk}/'
            )

        # Уведомление для менеджера
        managers = ProjectMember.objects.filter(project=self.project, role='manager')
        for manager in managers:
            if manager.user != self.request.user and manager.user != task.assigned_to:
                Notification.objects.create(
                    user=manager.user,
                    message=f'Новая задача "{task.title}" в проекте "{self.project.name}"',
                    link=f'/tasks/{task.pk}/'
                )

        messages.success(self.request, f'Задача "{task.title}" создана!')
        return redirect('projects:detail', pk=self.project.pk)


@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Task.STATUS_CHOICES):
            task.status = status
            task.save()
            messages.success(request, 'Статус задачи обновлён!')
    return redirect('projects:detail', pk=task.project.pk)


# УВЕДОМЛЕНИЯ
@login_required
def notifications_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'notifications/list.html', {'notifications': notifications})


@login_required
def notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect('notifications_list')


@login_required
def notification_read_all(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect('notifications_list')