"""
ASGI config for sparkmeet project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
import meeting.socket_events

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sparkmeet.settings')

django_asgi_app = get_asgi_application()

from .socket import sio
import socketio

application = socketio.ASGIApp(
    socketio_server = sio,
    other_asgi_app = django_asgi_app
)
