import sys
import os

sys.path.append('/home/Victoria/htdocs/Test/myproject')
sys.path.append('/home/Victoria/htdocs/Test')  # If 'myproject' is inside another folder

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
