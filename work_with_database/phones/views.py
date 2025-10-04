from .models import Phone
from django.shortcuts import render, redirect, get_object_or_404
def index(request):
    return redirect('catalog')


def show_catalog(request):
    template = 'catalog.html'
    sort_param = request.GET.get('sort', 'name')
    if sort_param == 'name':
        ordering_field = 'name'
    elif sort_param == 'min_price':
        ordering_field = 'price'
    elif sort_param == 'max_price':
        ordering_field = '-price'
    else:
        ordering_field = 'name'
        sort_param = 'name'
    phones = Phone.objects.all().order_by(ordering_field)
    context = {
        'phones': phones,
        'current_sort': sort_param,
    }
    return render(request, template, context)


def show_product(request, slug):
    template = 'product.html'
    phone = get_object_or_404(Phone, slug=slug)
    context = {
        'phone': phone,
    }
    return render(request, template, context)
