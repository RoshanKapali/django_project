from django.shortcuts import render, redirect
from django.http import HttpResponse
from gadget.models import Login
# Create your views here.
def login(request):
    if request.method == 'GET':
        return render(request, 'body/login.html')
    
    elif request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        print(username, password)
        
        l = Login(username=username, password=password)
        l.save()
        
        return redirect("login")