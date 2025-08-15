from django.http import JsonResponse

def hello_world(request):
    return JsonResponse(
        {"message": "Hello, World! Setting up Django with Cassandra!"},
        status=200,
    )