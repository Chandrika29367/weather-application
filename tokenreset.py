from itsdangerous import URLSafeTimedSerializer
from key import secret_key
def token(data,salt):
    serializer= URLSafeTimedSerializer(secret_key)
    return serializer.dumps(data,salt=salt)
'''print(token)
print(serializer.loads(token,salt='confirmation',max_age=120))'''