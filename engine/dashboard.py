"""Static, escaped bilingual dashboard. No network access or float financial math."""
from pathlib import Path
import json
import html
from decimal import Decimal, localcontext
from datetime import datetime


def esc(x):
    return html.escape(str(x), quote=True)


def tr(en, tur):
    return f'<span lang="en">{esc(en)}</span><span lang="tr" hidden>{esc(tur)}</span>'


def number(value):
    with localcontext() as ctx:
        ctx.prec = 130
        return format(Decimal(value), ',f')


def chart(ticker, series):
    values = [next(a for a in s['assets'] if a['ticker'] == ticker) for s in series]
    if len({a['decimals_reported'] for a in values}) != 1:
        return tr('Chart unavailable: decimals changed.', 'Grafik gösterilemiyor: decimals değişti.')
    with localcontext() as ctx:
        ctx.prec = 130
        ys = [Decimal(a['token_units_reported']) for a in values]
        lo, hi = min(ys), max(ys)
        times = [datetime.fromisoformat(s['block']['block_timestamp_utc']).timestamp() for s in series]
        duration = times[-1] - times[0]
        pts = [(40 + 600 * (t-times[0]) / duration if duration else 340, 140-float((y-lo)/(hi-lo))*100 if hi != lo else 90) for t,y in zip(times,ys)]
    dots = ''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3"><title>{esc(s["block"]["block_timestamp_utc"])} · {esc(a["token_units_reported"])}</title></circle>' for (x,y),s,a in zip(pts,series,values))
    return f'<svg viewBox="0 0 680 180" role="img" aria-label="{esc(ticker)} sampled token supply"><title>{esc(ticker)}: {len(series)} sampled observations; range {esc(lo)} to {esc(hi)}</title><path d="M40 145H640"/><polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in pts)}"/>{dots}<text x="40" y="170">{esc(series[0]["block"]["block_timestamp_utc"][:10])}</text><text x="540" y="170">{esc(series[-1]["block"]["block_timestamp_utc"][:10])}</text></svg><p class="micro">{tr("Observed range", "Gözlenen aralık")}: {esc(number(lo))} – {esc(number(hi))}</p>'


def render_dashboard(root: Path):
    def read(n): return json.loads((root/'data'/f'{n}.json').read_text())
    history=read('history')['snapshots']; latest=history[-1]; block=latest['block']
    b20=read('b20_latest'); bs={a['ticker']:a for a in b20['assets']}
    alerts=read('alerts'); comparison={a['ticker']:a for a in read('comparison')['results']}
    cards=[]
    names={'AAPLc':'Apple','NVDAc':'NVIDIA','TSLAc':'Tesla'}
    for a in latest['assets']:
        ticker=a['ticker']; b=bs[ticker]; delta=comparison[ticker]['raw_supply_pct_change']
        change=esc(delta+'%' if delta is not None else '—')
        cards.append(f'''<article class="asset-card" data-ticker="{esc(ticker)}"><div class="asset-heading"><div class="asset-icon">{esc(ticker[0])}</div><div><h3>{esc(ticker)}</h3><p>{esc(names[ticker])}</p></div><span class="pill">B20</span></div>
<p class="metric-label">{tr('Reported token supply','Bildirilen token arzı')}</p><p class="supply">{esc(number(a['token_units_reported']))}</p><p class="delta">{change} <span>{tr('vs previous sample','önceki örneğe göre')}</span></p>
{chart(ticker,history)}<dl><div><dt>{tr('UI-adjusted supply','UI uyarlanmış arz')}</dt><dd>{esc(number(b['ui_adjusted_supply_units']))}</dd></div><div><dt>{tr('UI multiplier','UI çarpanı')}</dt><dd>{esc(b['ui_multiplier_factor'])}×</dd></div><div><dt>{tr('Pending multiplier','Bekleyen çarpan')}</dt><dd>{esc(b['new_ui_multiplier_wad'])+' WAD' if b['pending_multiplier_update'] else tr('None observed','Gözlenmedi')}</dd></div></dl>
<details><summary>{tr('Inspect contract evidence','Sözleşme kanıtını incele')}</summary><p>{tr('Contract address','Sözleşme adresi')}<br><a class="mono" href="https://basescan.org/address/{esc(a['address'])}">{esc(a['address'])}</a></p><p>{tr('Raw integer supply','Ham tam sayı arzı')}: <code>{esc(a['total_supply_raw'])}</code><br>Decimals: {a['decimals_reported']}</p><p>Runtime SHA-256<br><code>{esc(a['code_sha256'])}</code></p><p>{tr('Native B20 contracts: empty ERC-1967 slots do not establish absence of administrative powers.','Yerel B20 sözleşmeleri: boş ERC-1967 alanları yönetim yetkisi olmadığını kanıtlamaz.')}</p></details></article>''')
    rows=[]
    for event in alerts['events']:
        kind=event['kind'].replace('_',' ').lower()
        previous=event.get('previous'); current=event.get('current')
        def val(x): return x.get('units',x.get('raw',json.dumps(x))) if isinstance(x,dict) else str(x)
        rows.append(f'<tr data-event-ticker="{esc(event["ticker"])}"><th scope="row">{esc(event["ticker"])}</th><td>{esc(kind)}</td><td class="mono">{esc(val(previous))}<br><span class="muted">{tr("to", "sonra")}</span> {esc(val(current))}</td><td><a href="https://basescan.org/block/{event["from_block"]}">{event["from_block"]}</a><br><a href="https://basescan.org/block/{event["to_block"]}">{event["to_block"]}</a></td></tr>')
    files=['earlier','later','comparison','history','manifest','b20_latest','b20_history','b20_manifest','proxy_audit','proxy_history','proxy_manifest','alerts','alerts_manifest']
    links=''.join(f'<a href="data/{f}.json" download>{esc(f)}.json</a>' for f in files)
    api='<p>'+tr('Reference API evidence has not been collected. No reference value is inferred.','Referans API kanıtı henüz alınmadı. Referans değer tahmin edilmez.')+'</p>'
    if (root/'data/reference_api.json').exists():
        api='<p>'+tr('Official API observation is separate from the pinned RPC block. Values can differ because their observation times differ. NAV is not a live trade price.','Resmî API gözlemi sabit RPC bloğundan ayrıdır. Gözlem zamanları farklı olduğundan değerler farklı olabilir. NAV anlık işlem fiyatı değildir.')+'</p><a href="data/reference_api.json">'+tr('Inspect API snapshot and source status (JSON)','API kaydını ve kaynak durumunu incele (JSON)')+'</a>'
    if (root/'data/reference_api.json').exists():
        reference=read('reference_api')
        api += '<p>'+tr('Source status', 'Kaynak durumu')+': <strong>'+esc(reference['status'])+'</strong> · '+tr('Retrieved', 'Alındığı zaman')+': '+esc(reference.get('captured_at_utc') or '—')+'</p>'
        if reference['status'] != 'AVAILABLE':
            api += '<p class="notice">'+tr('The latest API refresh failed. Any values below are retained historical evidence.', 'Son API yenilemesi başarısız. Aşağıdaki değerler saklanan geçmiş kanıtlardır.')+'</p>'
        api_cards=[]
        core={a['ticker']:a for a in latest['assets']}
        for item in reference.get('assets',[]):
            def shown(key):
                return esc(item[key]) if item.get(key) is not None else tr('Unavailable', 'Kullanılamıyor')
            supply=item.get('total_supply_token_units')
            diff=None if supply is None else Decimal(supply) != Decimal(core[item['ticker']]['token_units_reported'])
            relation=tr('Not comparable', 'Karşılaştırılamıyor') if diff is None else tr('Values differ — observations are not time-aligned', 'Değerler farklı — gözlemler aynı zamana ait değil') if diff else tr('Same reported supply at different observation times', 'Farklı gözlem zamanlarında aynı bildirilen arz')
            api_cards.append('<article class="api-item"><h3>'+esc(item['ticker'])+'</h3><p>'+tr('API token supply', 'API token arzı')+'<br><strong>'+shown('total_supply_token_units')+'</strong></p><p>'+relation+'</p><p>'+tr('API multiplier', 'API çarpanı')+': '+shown('multiplier')+'</p><p>'+tr('NAV reference value', 'NAV referans değeri')+': '+shown('nav_reference_value')+'<br>'+tr('Currency not specified by API', 'Para birimi API tarafından belirtilmemiş')+'</p><p>'+tr('NAV updated', 'NAV güncellendi')+': '+shown('nav_updated_at_utc')+'</p></article>')
        api += '<div class="api-grid">'+''.join(api_cards)+'</div>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Reproducible Base tokenized stock evidence: pinned supply observations, B20 multipliers, sampled changes and source files."><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'"><meta name="referrer" content="no-referrer"><title>Equity Evidence Lens — Base stock evidence</title><link rel="stylesheet" href="assets/app.css"><script src="assets/app.js" defer></script></head><body>
<a class="skip" href="#main">{tr('Skip to content','İçeriğe geç')}</a><header><a class="brand" href="#"><span class="brand-mark">E</span>Equity Evidence <strong>Lens</strong></a><nav aria-label="Primary"><a href="#assets">{tr('Assets','Varlıklar')}</a><a href="#changes">{tr('Changes','Değişimler')}</a><a href="#sources">{tr('Evidence','Kanıtlar')}</a></nav><button id="language" type="button" aria-label="Switch language to Turkish">Türkçe</button></header>
<main id="main"><section class="hero"><div><p class="eyebrow">BASE MAINNET / READ-ONLY OBSERVATORY</p><h1>{tr('Every number.','Her sayı.')}<br><em>{tr('A traceable source.','İzlenebilir bir kaynak.')}</em></h1><p class="lead">{tr('Inspect tokenized stocks through evidence, not assumptions. Follow reported supply, B20 adjustments and changes between verified Base observations.','Tokenlaştırılmış hisseleri varsayımlarla değil kanıtlarla inceleyin. Bildirilen arzı, B20 ayarlamalarını ve doğrulanmış Base gözlemleri arasındaki değişimleri izleyin.')}</p><a class="primary" href="#assets">{tr('Explore the evidence','Kanıtları incele')}</a><a class="secondary" href="data/history.json" download>{tr('Download history JSON','Geçmiş JSON indir')}</a></div><aside class="snapshot"><p class="eyebrow">{tr('LATEST SUCCESSFUL OBSERVATION','SON BAŞARILI GÖZLEM')}</p><p class="block">#{block['number']:,}</p><p><time id="observed-at" datetime="{esc(latest['captured_at_utc'])}">{esc(latest['captured_at_utc'])}</time></p><p id="freshness" role="status">{tr('Fixed snapshot — check the timestamp','Sabit kayıt — zaman damgasını kontrol edin')}</p><hr><div class="snapshot-grid"><div><strong>{len(history)}</strong><span>{tr('observations','gözlem')}</span></div><div><strong>{alerts['event_count']}</strong><span>{tr('sampled changes','örneklenmiş değişim')}</span></div><div><strong>3</strong><span>{tr('contracts','sözleşme')}</span></div></div></aside></section>
<div class="notice">{tr('Token supply is not proof of stock reserves. UI-adjusted units are not a USD valuation. Observed changes are not proof of an exploit.','Token arzı hisse rezervlerinin kanıtı değildir. UI uyarlanmış birimler USD değerlemesi değildir. Gözlenen değişimler saldırı kanıtı değildir.')}</div>
<section id="assets"><div class="section-heading"><div><p class="eyebrow">{tr('THE WATCHLIST','İZLEME LİSTESİ')}</p><h2>{tr('Three assets. One evidence standard.','Üç varlık. Tek kanıt standardı.')}</h2></div><span class="pill">Base · 8453</span></div><p>{tr('Supply charts show sampled observations over time. Dashed lines do not establish activity between samples; vertical ranges do not start at zero.','Arz grafikleri zamana göre örneklenmiş gözlemleri gösterir. Kesikli çizgiler ara örneklerdeki hareketi kanıtlamaz; dikey aralıklar sıfırdan başlamaz.')}</p><div class="asset-grid">{''.join(cards)}</div></section>
<section id="changes"><div class="section-heading"><div><p class="eyebrow">{tr('CHANGE REVIEW','DEĞİŞİM İNCELEMESİ')}</p><h2>{tr('What changed between samples?','Örnekler arasında ne değişti?')}</h2></div><label>{tr('Filter asset','Varlık filtresi')} <select id="asset-filter"><option value="all">All / Tümü</option><option>AAPLc</option><option>NVDAc</option><option>TSLAc</option></select></label></div><p>{tr('These are observed differences, not transaction events. Exact timing, cause and intermediate changes remain unknown.','Bunlar gözlenen farklardır, işlem olayları değildir. Kesin zaman, neden ve aradaki değişimler bilinmiyor.')}</p><p id="filter-count" role="status"></p><div class="table-scroll" tabindex="0" role="region" aria-label="Sampled changes"><table><thead><tr><th>{tr('Asset','Varlık')}</th><th>{tr('Observation','Gözlem')}</th><th>{tr('Previous / current','Önceki / güncel')}</th><th>{tr('Block interval','Blok aralığı')}</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div><p><a href="data/alerts.json" download>{tr('Download complete change review','Tüm değişim incelemesini indir')}</a></p></section>
<section id="reference"><p class="eyebrow">{tr('A SECOND SOURCE','İKİNCİ KAYNAK')}</p><h2>{tr('Official reference data','Resmî referans veri')}</h2>{api}<div id="api-reference"></div></section>
<section id="sources"><p class="eyebrow">{tr('OPEN THE EVIDENCE','KANITI AÇIN')}</p><h2>{tr('Built to be checked.','Doğrulanmak için tasarlandı.')}</h2><div class="method-grid"><article><h3>01 / {tr('Observe','Gözlemle')}</h3><p>{tr('Read-only calls to mainnet.base.org. Supply, decimals, runtime code and B20 fields are pinned to one Base block, whose identity is checked again after collection.','mainnet.base.org üzerinde salt-okunur sorgular. Arz, decimals, runtime kodu ve B20 alanları tek Base bloğuna sabitlenir; toplama sonrasında blok kimliği tekrar denetlenir.')}</p></article><article><h3>02 / {tr('Compare','Karşılaştır')}</h3><p>{tr('Exact integer and decimal calculations preserve precision. Historical observations are retained. The daily refresh publishes only after validation succeeds.','Tam sayı ve ondalık hesaplamalar hassasiyeti korur. Geçmiş gözlemler saklanır. Günlük yenileme yalnızca doğrulama başarılı olduğunda yayımlanır.')}</p></article><article><h3>03 / {tr('Reproduce','Yeniden doğrula')}</h3><p>{tr('Download the source JSON and SHA-256 manifests. File hashes detect file changes; RPC observations are not cryptographic state proofs.','Kaynak JSON ve SHA-256 manifestlerini indirin. Dosya hash değerleri dosya değişimlerini belirler; RPC gözlemleri kriptografik durum ispatı değildir.')}</p></article></div><details><summary>{tr('All evidence files (JSON)','Tüm kanıt dosyaları (JSON)')}</summary><div class="downloads">{links}</div></details><p class="mono hash">{tr('Pinned block hash','Sabit blok hash değeri')}: {esc(block['hash'])}</p><div class="source-links"><a href="https://basescan.org/block/{block['number']}">BaseScan</a><a href="https://www.base.org/assets">{tr('Official asset registry','Resmî varlık listesi')}</a><a href="https://github.com/dogukanerer/equity-evidence-lens">{tr('Source code & workflow','Kaynak kod ve iş akışı')}</a><a href="https://api.coinbase.com/v1/tokenized-stocks">Coinbase API</a></div></section>
<footer><strong>Equity Evidence Lens</strong><p>{tr('Independent public-data research tool. No wallet connection, transactions or investment recommendations. No claim of Base, Coinbase or issuer endorsement. Daily updates can be delayed; a failed update retains the last verified snapshot.','Bağımsız kamusal veri araştırma aracı. Cüzdan bağlantısı, işlem veya yatırım önerisi yoktur. Base, Coinbase veya ihraççı onayı iddia edilmez. Günlük güncellemeler gecikebilir; başarısız güncelleme son doğrulanmış kaydı korur.')}</p></footer></main></body></html>'''
