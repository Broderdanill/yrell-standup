#!/usr/bin/env python3
"""Optional Chromium CSS layout smoke test, not an Angular or Helix runtime test.
Run: python3 tests/test_layout.py [output-directory]
Requires Python Playwright and Chromium (or Playwright's installed browser).
"""
from pathlib import Path
import sys, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
CSS=(ROOT/'library/src/view-components/yrell-standup/runtime/yrell-standup.component.scss').read_text()
# Static DOM fixture of the runtime classes and typical Swedish labels. No SDK simulation.
NAMES=['Anna Svensson','Johan Nilsson','Lisa Karlsson','Erik Johansson','Sofia Lindgren']

def fixture(mode='live', dark=False, count=5):
    names=(NAMES+['Deltagare '+str(i) for i in range(6,count+1)])[:count]
    active_index=min(3,len(names)-1)
    def row(i,name):
        done=mode in ('finished','focus-finished') or i<active_index
        state='spoken finished' if done else 'active' if i==active_index else ''
        flag='<button class="ys-row-icon ys-flag-icon" title="Uppföljning"><svg viewBox="0 0 24 24"><path d="M5 21V4m0 1c5-4 9 4 14 0v11c-5 4-9-4-14 0"/></svg></button>' if i in (2,3) else ''
        check='<span class="ys-row-state"><svg viewBox="0 0 24 24"><path d="m5 12 4 4L19 6"/></svg></span>' if done else ''
        return f'<div class="ys-person {state}"><span class="avatar" style="--avatar-hue:{i*71}">{"".join(x[0] for x in name.split()[:2])}</span><div class="ys-person-name"><strong>{name}</strong></div><span class="ys-row-icons">{flag}{check}</span></div>'
    queue=''.join(row(i,name) for i,name in enumerate(names))
    prompts=''.join(f'<div class="ys-prompt"><span>{i+1}</span>{q}</div>' for i,q in enumerate(['Vad gjorde jag igår?','Vad ska jag göra idag?','Behöver jag hjälp eller har jag blockers?']))
    queue_panel=f'<aside class="ys-panel ys-queue"><div class="section-head"><h3>Talarkö <span class="count">{count}</span></h3><button class="ys-row-icon" title="Uppföljning">⚑ 2</button><button class="quiet">Ändra</button></div><div class="ys-queue-list">{queue}</div></aside>'
    hero='<div class="ys-focus-hero"><div class="ys-speaker"><small class="ys-sr-only">Aktiv talare</small><div class="ys-speaker-person"><span class="avatar large" style="--avatar-hue:213">EJ</span><div><h2>Erik Johansson</h2><small class="next">Nästa: Sofia Lindgren</small></div></div></div><div class="ys-clock"><div class="ys-ring" style="--progress:65%"><div><strong>01:18</strong><small>Inom tiden</small></div></div><small class="ys-clock-limit">Max 02:00</small></div></div>'
    actions='<div class="ys-control-bar"><div class="ys-actions"><button class="ys-icon-action ys-help-icon" title="Behöver hjälp"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 0 1 6 0c0 2-3 2-3 4m0 3h.01"/></svg></button><button class="primary" id="next">Nästa talare →</button><button class="ys-icon-action" title="Pausa"><svg viewBox="0 0 24 24"><path d="M9 5v14m6-14v14"/></svg></button><button class="ys-icon-action ys-flag-icon flagged" title="Uppföljning"><svg viewBox="0 0 24 24"><path d="M5 21V4m0 1c5-4 9 4 14 0v11c-5 4-9-4-14 0"/></svg></button></div></div>'
    topic='<aside class="ys-panel ys-topics"><div class="section-head"><h3>Uppföljning <span class="count">0</span></h3><button class="quiet">+ Ny punkt</button></div><div class="ys-topic-empty"><span class="ys-empty-mark">✓</span><p>Inget att följa upp ännu.</p><small>Samla frågor för efter mötet här.</small></div></aside>'
    header='<header class="ys-header"><nav><button class="selected">Standup</button><button>Historik</button><button>Inställningar</button></nav><div class="ys-header-right"><small class="muted">Sandbox</small><span class="ys-sync">Live</span><button class="quiet">Presentera</button></div></header>'
    toolbar='<div class="ys-toolbar context-toolbar"><button class="ys-context-button"><span class="context-icon">TA</span><span class="context-name"><strong>Team Atlas</strong><small>Morgonstandup</small></span><span class="context-chevron">⌄</span></button><span class="context-spacer"></span></div>'
    if mode=='picker':
        toolbar=toolbar[:-6]+'<section class="ys-team-picker"><div class="section-head"><h3>Byt team</h3><button class="quiet">×</button></div><input type="search" placeholder="Sök team…"><div class="ys-team-list">'+''.join(f'<button class="ys-team-row {"chosen" if i==0 else ""}"><span class="context-icon">T{name[0]}</span><span class="team-row-label"><strong>Team {name}</strong><small>{5-i} medlemmar</small></span>{"✓" if i==0 else ""}</button>' for i,name in enumerate(['Atlas','Orion','Nova','Flux']))+'</div><div class="ys-picker-profiles"><small>Standups i Team Atlas</small><button class="ys-profile-row chosen">Morgonstandup <span>✓</span></button><button class="ys-profile-row">Sprintavstämning</button></div><div class="ys-picker-create"><button class="quiet">+ Skapa team</button></div></section></div>' 
    if mode in ('picker','create','create-error'):
        # In runtime the context toolbar is nested inside the compact header.
        # Test the real containing-block relationship; the old standalone fixture missed it.
        if mode=='picker':
            toolbar=toolbar.replace('Team Atlas</strong>','Team Atlas med ett mycket långt teamnamn</strong>',1)
        else:
            form='<section class="ys-team-picker"><div class="section-head ys-create-head"><h3>Skapa team</h3><button class="quiet">×</button></div><div class="ys-new-team"><p class="muted">Ge teamet ett namn. Du läggs till som medlem och en daglig standup skapas automatiskt.</p><label>Teamnamn<input placeholder="T.ex. Team Plattform"></label>'
            if mode=='create-error':form+='<p class="ys-create-error" role="alert">Ange ett unikt teamnamn (max 150 tecken).</p>'
            form+='<div class="ys-actions"><button class="quiet">Avbryt</button><button class="primary">Skapa team</button></div></div></section>'
            toolbar=toolbar[:-6]+form+'</div>'
        toolbar=toolbar.replace('<span class="context-spacer"></span>','')
        header='<header class="ys-header">'+toolbar+'<nav><button class="selected" aria-label="Standup">▷</button><button aria-label="Historik">↺</button><button aria-label="Inställningar">⚙</button></nav><div class="ys-header-right"><span class="ys-sync">Live</span></div></header>'
        toolbar=''
    heading=f'<div class="ys-meeting-head"><div><small class="eyebrow">Team Atlas</small><h1>Morgonstandup</h1><div class="meeting-meta"><span class="ys-phase {"complete" if mode=="finished" else ""}">{"Redo att avsluta" if mode=="finished" else "Pågår"}</span><span>{count if mode in ("finished","focus-finished") else active_index} / {count} klara</span><span class="numeric duration">01:18</span></div></div><button class="quiet">Mötesalternativ ▾</button></div><div class="ys-progress"><div style="width:{100 if mode in ("finished","focus-finished") else active_index/count*100}%"></div></div>'
    if mode=='start':
        body=f'<div class="ys-start"><div class="ys-start-head"><div><small class="eyebrow">Team Atlas</small><h1>Morgonstandup</h1><p class="muted start-meta"><span>{count} deltagare</span><span>02:00 per talare</span><span>Slumpad ordning</span></p></div><div class="ys-actions start-actions"><button class="primary" id="start">Starta standup →</button></div></div><div class="ys-start-grid"><section class="ys-panel"><div class="section-head"><h3>Deltagare idag <span class="count">{count}</span></h3><button class="quiet">Ändra</button></div><div class="ys-roster">'+''.join(f'<label><span class="avatar">{"".join(x[0] for x in n.split()[:2])}</span>{n}</label>' for n in names)+f'</div></section><section class="ys-panel"><div class="section-head"><h3>Dagens frågor</h3></div>{prompts}</section></div></div>'
    elif mode=='finished':
        body=heading+f'<div class="ys-columns">{queue_panel}<main class="ys-panel ys-focus"><div class="ys-finished"><div class="ys-finish-symbol">✓</div><small class="eyebrow">Sammanfattning</small><h2>Alla talare är klara</h2><p class="ys-summary-meta"><span>{count} klara</span><span>01:18</span></p><p class="muted">Inga öppna uppföljningspunkter.</p><button class="primary" id="end">Avsluta standup</button></div></main>{topic}</div>'
    elif mode=='presentation':
        header='<header class="ys-header"><div class="ys-header-right"><small>Sandbox</small><span class="ys-sync">Live</span><button class="quiet">Stäng presentation</button></div></header>'
        toolbar='';body=heading+f'<div class="ys-columns"><main class="ys-panel ys-focus">{hero}<div class="ys-questions"><h3>Dagens frågor</h3>{prompts}</div></main></div>'
    else:
        if mode=='off':hero=hero[:hero.index('<div class="ys-clock">')]+'</div>';hero=hero.replace('ys-focus-hero"','ys-focus-hero no-timer"')
        body=heading+f'<div class="ys-columns">{queue_panel}<main class="ys-panel ys-focus">{hero}<div class="ys-questions"><h3>Dagens frågor</h3>{prompts}</div>{actions}</main></div>'
    # Build the focus-mode static DOM using the shipped runtime class names.
    if mode in ('focus','focus-open','focus-off','focus-finished'):
        toolbar=toolbar.replace('<span class="context-spacer"></span>','')
        header='<header class="ys-header">'+toolbar+'<nav><button class="selected" aria-label="Standup">▷</button><button aria-label="Historik">↺</button><button aria-label="Inställningar">⚙</button></nav><div class="ys-header-right"><span class="ys-sync">Live</span><button class="layout-toggle" aria-label="Visa översikt">▤</button><button class="quiet">Presentera</button></div></header>'
        toolbar=''
        heading=heading.replace('<small class="eyebrow">Team Atlas</small><h1>Morgonstandup</h1>','').replace('Mötesalternativ ▾','⋯')
        hero=hero.replace('<small class="ys-clock-limit">Max 02:00</small>','')
        if mode=='focus-off':hero=hero[:hero.index('<div class="ys-clock">')]+'</div>';hero=hero.replace('ys-focus-hero"','ys-focus-hero no-timer"');heading=heading.replace('<span class="numeric duration">01:18</span>','')
        center=hero+'<div class="ys-questions"><div class="ys-prompt-dots"><button class="ys-prompt-dot chosen" aria-label="Fråga 1"></button><button class="ys-prompt-dot" aria-label="Fråga 2"></button><button class="ys-prompt-dot" aria-label="Fråga 3"></button></div><p class="ys-current-prompt">Vad gjorde jag igår?</p></div>'+actions
        if mode=='focus-finished':center='<div class="ys-finished"><div class="ys-finish-symbol">✓</div><h2>Alla talare är klara</h2><p>5 klara · 01:18</p><button class="primary" id="end">Avsluta standup</button></div>'
        body=heading+f'<div class="ys-columns focus-mode">{queue_panel}<main class="ys-panel ys-focus">{center}</main>'+(topic if mode=='focus-open' else '')+'</div>'
    colors='color:#ebeff5;background:#202730;color-scheme:dark;--adapt-color-surface:#202730;--adapt-color-text:#ebeff5' if dark else 'color:#1d2838;background:#fff;color-scheme:light;--adapt-color-surface:#fff;--adapt-color-text:#1d2838'
    return f'<!doctype html><html lang="sv"><head><meta charset="utf-8"><style>body{{margin:0;font:14px Arial,sans-serif;{colors}}}.host{{height:52px;display:flex;align-items:center;gap:16px;padding:0 18px;border-bottom:1px solid #a3aab5;background:color-mix(in srgb,currentColor 4%,transparent)}}.host b{{font-size:19px}}.host small{{opacity:.7}}.host strong{{color:#e44432}}.view{{padding:16px 0 0}}{CSS}</style></head><body><div class="host"><b><strong>›</strong> bmc helix</b>Yrell Standup <small>Layouttest · 0.7.1 (ej Helix-runtime)</small></div><div class="view"><section class="ys {"presentation" if mode=="presentation" else "focus-workspace" if mode.startswith("focus") else ""}">{header}{toolbar}{body}</section></div></body></html>'

if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else None
    if out:out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        executable=shutil.which('chromium') or shutil.which('chromium-browser')
        browser=pw.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox'])
        for mode,w,h,dark,n,target in [('live',1649,780,False,5,'#next'),('live',1366,650,False,30,'#next'),('live',1024,640,True,5,'#next'),('live',390,780,False,5,'#next'),('off',1366,650,False,5,'#next'),('start',1366,650,False,20,'#start'),('finished',1366,650,False,5,'#end'),('presentation',1366,768,True,5,None),('picker',1366,768,False,5,None),('picker',390,768,True,5,None),('focus',1649,780,False,5,'#next'),('focus',390,650,False,5,'#next'),('focus',1024,640,True,30,'#next'),('focus-open',1366,650,False,30,'#next'),('focus-off',390,650,False,5,'#next'),('focus-finished',1366,650,False,5,'#end'),('create',1649,780,False,5,None),('create',390,768,True,5,None),('create-error',320,640,False,5,None)]:
            page=browser.new_page(viewport={'width':w,'height':h});page.set_content(fixture(mode,dark,n));
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),f'horizontal overflow {mode} {w}'
            if target:
                rect=page.locator(target).bounding_box();assert rect and rect['y']+rect['height']<=h,f'action below fold {mode} {w}: {rect}'
            if mode in ('live','off'):assert page.locator('.ys-control-bar').bounding_box()['y']<page.locator('.ys-questions').bounding_box()['y']
            if mode in ('picker','create','create-error'):
                picker=page.locator('.ys-team-picker').bounding_box();trigger=page.locator('.ys-context-button').bounding_box();assert picker and trigger and abs(picker['x']-trigger['x'])<2 and picker['y']>=trigger['y']+trigger['height']-2
                assert page.locator('.ys-meeting-head').bounding_box()['y'] < picker['y']+picker['height'], 'picker must overlay rather than push content'
                assert picker['width']>=min(280,w-32),f'picker too narrow: {picker}'
                assert picker['x']+picker['width']<=w+1
                assert page.locator('.ys-team-picker').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'), 'internal horizontal clipping'
                if mode=='picker':assert page.locator('.ys-team-list').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
                else:
                    assert page.locator('.ys-team-list').count()==0
                    for element in page.locator('.ys-new-team input,.ys-new-team button').all():
                        rect=element.bounding_box();assert rect['x']>=picker['x'] and rect['x']+rect['width']<=picker['x']+picker['width']+1,rect
            if n==30 and mode in ('live','focus-open'):assert page.locator('.ys-queue-list').evaluate('(e)=>e.scrollHeight>e.clientHeight')
            print(f'PASS CSS fixture {mode} {w}x{h} dark={dark} roster={n}')
            if mode.startswith('focus'):
                assert page.locator('.ys-queue').count()==1
                assert page.locator('.ys-topics').count()==int(mode=='focus-open')
                q=page.locator('.ys-queue').bounding_box(); main=page.locator('.ys-focus').bounding_box()
                if w>680:assert q['x']+q['width']<=main['x']+1
                else:assert q['y']>=main['y']+main['height']-1
            if out and (mode.startswith('focus') or (mode=='live' and w in (1649,1024,390)) or mode in ('start','finished','picker','create','create-error')):page.screenshot(path=str(out/f'{mode}-{w}.png'),full_page=False)
            page.close()
        browser.close()
