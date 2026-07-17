from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

# Create your views here.


# class TestView(APIView):

#     def get(self, request):

#         try:
#             data = request.data
#             print(request.data)
#             return Response({
#                 "message": "Hii, Server is working",
#                 "data": data
#             },
#             status=status.HTTP_200_OK
#             )
        
#         except Exception as err:
#             return Response({
#                 "error": "Invalid data"
#             },
#             status=status.HTTP_404_NOT_FOUND
#             )
