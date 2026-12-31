import urllib.request, http.cookiejar, urllib.parse
cj=http.cookiejar.CookieJar()
opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
# signup
data=urllib.parse.urlencode({'name':'Test','email':'test@test.com','password':'pass'}).encode()
try:
    opener.open('http://127.0.0.1:5000/signup', data)
except Exception as e:
    print('signup err', e)
# login
data=urllib.parse.urlencode({'email':'test@test.com','password':'pass'}).encode()
try:
    opener.open('http://127.0.0.1:5000/login', data)
except Exception as e:
    print('login err', e)
r=opener.open('http://127.0.0.1:5000/create-cv')
html=r.read().decode()
open(r'C:\Users\User\Desktop\CV-Maker\rendered.html','w',encoding='utf-8').write(html)
print('len', len(html))
