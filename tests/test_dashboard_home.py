import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def read(p): return (ROOT/p).read_text(encoding='utf-8')
def test_dashboard_is_homepage():
    idx=read('site/index.html'); dash=read('site/dashboard.html')
    assert idx==dash
    assert 'Full Map' in idx and 'Dedicated to my Parents Bill and Beverly Tucker' in idx
    assert 'rel="canonical" href="https://tri-state-grant-matrix.pages.dev/"' in idx
    assert '1,922' in idx and '1,634' in idx
def test_catalog_preserved_and_linked():
    cat=read('site/catalog.html')
    assert 'Grant Catalog' in cat and 'rel="canonical" href="https://tri-state-grant-matrix.pages.dev/catalog"' in cat
    assert './catalog.html' in read('site/index.html')
def test_routing_metadata():
    sm=read('site/sitemap.xml'); assert '/catalog</loc>' in sm and '/dashboard</loc>' not in sm
    man=json.loads(read('site/manifest.webmanifest')); assert man['start_url']=='/'
    assert any(s['url']=='/catalog' for s in man['shortcuts'])
    sw=read('site/service-worker.js'); assert 'catalog.html' in sw and 'v17' in sw
