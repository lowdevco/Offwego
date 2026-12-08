from django.shortcuts import render


def index(request):
    return render(request, 'index.html')


def explore(request):
    return render(request, 'explore.html')


def about(request):
    return render(request, 'about.html')


def planner(request):
    return render(request, 'planner.html')


def results(request):
    return render(request, 'results.html')
