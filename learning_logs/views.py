from django.shortcuts import render, get_object_or_404
from django.http import HttpResponseRedirect, Http404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from .models import Topic, Entry
from .forms import TopicForm, EntryForm


# Create your views here.

def index(request):
    """学习笔记的主页"""
    return render(request, 'learning_logs/index.html')


@login_required
def topics(request):
    """显示所有的主题"""
    topic_list = Topic.objects.filter(owner=request.user).order_by('date_added')
    context = {'topics': topic_list}
    return render(request, 'learning_logs/topics.html', context)


@login_required
def topic(request, topic_id):
    """显示单个主题及其所有条目"""
    # topic_obj = Topic.objects.get(id=topic_id)
    topic_obj = get_object_or_404(Topic, id=topic_id)
    # 确认请求的主题属于当前用户
    check_topic_owner(topic_obj, request.user)
    entries = topic_obj.entry_set.order_by('-date_added')
    context = {'topic': topic_obj, 'entries': entries}
    return render(request, 'learning_logs/topic.html', context)


@login_required
def new_topic(request):
    """添加新主题"""
    if request.method != 'POST':
        # 未提交数据：创建一个新表单
        form = TopicForm()
    else:
        # post提交的数据，对数据进行处理
        form = TopicForm(request.POST)
        if form.is_valid():
            new_topic_obj = form.save(commit=False)
            new_topic_obj.owner = request.user
            new_topic_obj.save()
            return HttpResponseRedirect(reverse('learning_logs:topics'))

    context = {'form': form}
    return render(request, 'learning_logs/new_topic.html', context)


@login_required
def new_entry(request, topic_id):
    """在特定的主题中添加条目"""
    topic_obj = Topic.objects.get(id=topic_id)
    check_topic_owner(topic_obj, request.user)
    if request.method != 'POST':
        # 未提交数据，创建一个空表单
        form = EntryForm()
    else:
        # post提交的数据，对数据进行处理
        form = EntryForm(data=request.POST)
        if form.is_valid():
            new_entry_obj = form.save(commit=False)
            new_entry_obj.topic = topic_obj
            new_entry_obj.save()
            return HttpResponseRedirect(reverse('learning_logs:topic', args=[topic_id]))
    context = {'topic': topic_obj, 'form': form}
    return render(request, 'learning_logs/new_entry.html', context)


@login_required
def edit_entry(request, entry_id):
    # 编辑既有条目
    entry_obj = Entry.objects.get(id=entry_id)
    topic_obj = entry_obj.topic
    check_topic_owner(topic_obj, request.user)
    if request.method != 'POST':
        # 初次请求，使用当前条目填充表单
        form = EntryForm(instance=entry_obj)
    else:
        # post提交的数据，对数据进行处理
        form = EntryForm(instance=entry_obj, data=request.POST)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse('learning_logs:topic', args=[topic_obj.id]))
    context = {'entry': entry_obj, 'topic': topic_obj, 'form': form}
    return render(request, 'learning_logs/edit_entry.html', context)


def check_topic_owner(topic, user):
    """检查主题是否属于当前登录用户，不属于则抛出404"""
    if topic.owner != user:
        raise Http404
