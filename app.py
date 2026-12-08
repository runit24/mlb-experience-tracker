from flask import Flask, request, Response, jsonify
import requests
from urllib.parse import quote
from functools import lru_cache
from time import time
app=Flask(__name__,static_folder=None)
@app.get('/')
def home():
    return app.send_static_file('index.html') if app.static_folder else Response(open('index.html',encoding='utf8').read(),mimetype='text/html')
@lru_cache(maxsize=256)
def fetch(platform,tag,bucket):
    return requests.get('https://mlb26.theshow.com/universal_profiles/'+platform+'/'+quote(tag,safe=''),timeout=15,allow_redirects=False,headers={'User-Agent':'MLB Experience Tracker/1.0'})
@app.get('/api/profile')
def profile():
    p=request.args.get('platform',''); t=request.args.get('tag','').strip()
    if p not in ('psn','xbl','nsw','mlbts') or not t or len(t)>80 or any(c in t for c in '/\\?#'):
        return jsonify(error='Entrada inválida'),400
    try:
        r=fetch(p,t,int(time()//300))
        if r.status_code!=200:
            return jsonify(error='SDS HTTP '+str(r.status_code)),502
        return Response(r.text,mimetype='text/plain',headers={'Access-Control-Allow-Origin':'*','X-Content-Type-Options':'nosniff'})
    except requests.RequestException:
        return jsonify(error='SDS no responde'),502
