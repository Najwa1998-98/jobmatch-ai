import os
import django
from pathlib import Path
import sys
sys.path.insert(0, str(Path('.').resolve()))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobmatch.settings')

django.setup()
from django.conf import settings
print('EMAIL_BACKEND=', settings.EMAIL_BACKEND)
print('ANYMAIL=', getattr(settings, 'ANYMAIL', None))
print('EMAIL_HOST_USER=', settings.EMAIL_HOST_USER)

from django.core.mail import send_mail
recipient = os.environ.get('TEST_EMAIL_RECIPIENT', 'najwanabhen6@gmail.com')
try:
    sent = send_mail(
        'Test anymail Postmark - JobMatch',
        'Ceci est un test d\'envoi via anymail/Postmark depuis JobMatch.',
        settings.DEFAULT_FROM_EMAIL,
        [recipient],
        fail_silently=False,
    )
    print('send_mail returned:', sent)
except Exception as e:
    import traceback
    print('Exception during send_mail:', type(e), e)
    traceback.print_exc()
