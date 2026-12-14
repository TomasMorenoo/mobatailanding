import json
import os
import time
from datetime import datetime

import requests
from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

BASE = os.path.dirname(os.path.abspath(__file__))
SISTEMA_URL = os.getenv('SISTEMA_URL', 'https://system.mobatai.com').rstrip('/')
SISTEMA_API_URL = os.getenv('SISTEMA_API_URL', SISTEMA_URL).rstrip('/')
ADMIN_TOKEN = os.getenv('ADMIN_TOKEN', '')
CONFIG_DEFAULT = os.path.join(BASE, 'config.json')
CONFIG_PATH = os.getenv('CONFIG_PATH', CONFIG_DEFAULT)
CACHE_SEG = int(os.getenv('PLANES_CACHE_SEG', '300'))
CAMPOS_CONFIG = ('wa_number', 'negocios_activos', 'ahorro_anual')
SIN_DATOS = {'etapa': 'prueba', 'planes': [], 'prueba': {'dias': 0, 'pide_tarjeta': False}, 'destacado': None,
             'descuento_transferencia': 10, 'descuento_negocio_adicional': 30}

app = Flask(__name__)
_cache = {'t': 0, 'data': None}


@app.template_filter('pesos')
def pesos(n):
    return f'{round(n or 0):,}'.replace(',', '.')


def datos_sistema():
    ahora = time.time()
    if _cache['data'] and ahora - _cache['t'] < CACHE_SEG:
        return _cache['data']
    try:
        r = requests.get(SISTEMA_API_URL + '/cuenta/api/planes', timeout=4)
        r.raise_for_status()
        _cache.update(t=ahora, data=r.json())
    except Exception:
        app.logger.warning('No se pudieron leer los planes del sistema')
    return _cache['data'] or SIN_DATOS


def leer_config():
    for p in (CONFIG_PATH, CONFIG_DEFAULT):
        try:
            with open(p, encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            continue
    return {}


def _ctx():
    d = datos_sistema()
    final = d.get('etapa') == 'final'
    return dict(final=final, planes=d['planes'], prueba=d['prueba'], destacado=d['destacado'],
                desc_transferencia=d['descuento_transferencia'],
                desc_negocio=d['descuento_negocio_adicional'],
                textos=leer_config(), sistema_url=SISTEMA_URL,
                login_url=SISTEMA_URL + '/acceso', anio=datetime.now().year)


@app.route('/')
def index():
    return render_template('index.html', **_ctx())


@app.route('/index.html')
@app.route('/landing')
def index_viejo():
    return redirect(url_for('index'), 301)


@app.route('/precios')
def precios():
    if not _ctx()['final']:
        return redirect(url_for('index'))
    return redirect(url_for('index') + '#precios')


@app.route('/registro')
def registro():
    ctx = _ctx()
    if not ctx['final']:
        return render_template('registro.html', **ctx)
    planes = {p['id']: p for p in ctx['planes']}
    plan = request.args.get('plan')
    if plan not in planes:
        plan = ctx['destacado'] if ctx['destacado'] in planes else next(iter(planes), None)
    niveles = [n['id'] for n in planes[plan]['niveles']] if plan else []
    nivel = request.args.get('nivel')
    if nivel not in niveles:
        nivel = niveles[0] if niveles else None
    periodo = request.args.get('periodo')
    if periodo not in ('mensual', 'anual'):
        periodo = 'mensual'
    return render_template('registro.html', plan_sel=plan, nivel_sel=nivel, periodo_sel=periodo, **ctx)


@app.route('/registro.html')
@app.route('/empezar')
def registro_viejo():
    return redirect(url_for('registro', **request.args), 301)


@app.route('/terminos')
def terminos():
    return render_template('terminos.html', **_ctx())


@app.route('/privacidad')
def privacidad():
    return render_template('privacidad.html', **_ctx())


@app.route('/arrepentimiento')
def arrepentimiento():
    if not _ctx()['final']:
        return redirect(url_for('index'))
    return render_template('arrepentimiento.html', **_ctx())


@app.route('/baja')
def baja():
    if not _ctx()['final']:
        return redirect(url_for('index'))
    return render_template('baja.html', **_ctx())


@app.route('/admin')
def admin():
    return render_template('admin.html')


@app.route('/api/config', methods=['GET'])
def config_get():
    return jsonify(leer_config())


@app.route('/api/config', methods=['POST'])
def config_post():
    if not ADMIN_TOKEN or request.headers.get('Authorization') != f'Bearer {ADMIN_TOKEN}':
        return jsonify(error='Unauthorized'), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400)
    nuevo = {k: str(data.get(k) or '').strip()[:300] for k in CAMPOS_CONFIG}
    tmp = CONFIG_PATH + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(nuevo, f, ensure_ascii=False, indent=2)
    os.replace(tmp, CONFIG_PATH)
    return jsonify(ok=True)


@app.route('/health')
def health():
    return 'ok'


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5010')), debug=True)
