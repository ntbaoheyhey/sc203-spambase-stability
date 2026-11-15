"""Open the existing synthetic kit in offline Chromium on Kaggle only."""
import csv
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import zipfile


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    started=time.perf_counter();out=Path('kit-browser');out.mkdir()
    candidates=[Path(spec['local_archive'])] if spec.get('local_archive') else Path('/kaggle/input').rglob('dryrun-kit.zip')
    archives=[p for p in candidates if sha(p)==spec['archive_sha256']]
    assert len(archives)==1,'Expected exactly one verified T4 archive'
    public=out/'public';public.mkdir()
    with zipfile.ZipFile(archives[0]) as archive:
        for name in archive.namelist():
            rel=Path(name);assert not rel.is_absolute() and '..' not in rel.parts
            assert 'private-key' not in name
        archive.extractall(public)
    # The metric bootstrap sets offline pip globally. Its wheel archive does
    # not contain Playwright. Scope online installation to this subprocess;
    # keep the validated metric environment and browser test itself offline.
    browser_env=os.environ.copy()
    for key in ['PIP_NO_INDEX','PIP_FIND_LINKS']:
        browser_env.pop(key,None)
    with (out/'install.log').open('w') as log:
        subprocess.run([sys.executable,'-m','pip','install','--index-url',
            'https://pypi.org/simple','playwright==1.55.0'],env=browser_env,
            stdout=log,stderr=log,check=True)
        subprocess.run([sys.executable,'-m','playwright','install','--with-deps','chromium'],
            env=browser_env,stdout=log,stderr=log,check=True)
    print('BROWSER_INSTALLED',flush=True)
    from playwright.sync_api import sync_playwright
    errors=[];requests=[];checks=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--mute-audio'])
        context=browser.new_context(accept_downloads=True,viewport={'width':1200,'height':900})
        context.set_offline(True)
        page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url.split(':',1)[0]))
        page.goto((public/'index.html').resolve().as_uri())
        assert page.locator('main section').count()==3
        assert 'BẢN THỬ GIAO DIỆN' in page.locator('#identity').inner_text()
        checks.append('three_offline_items_render')
        page.locator('#export').click()
        assert 'Chưa có mục' in page.locator('#notice').inner_text()
        checks.append('empty_export_rejected')
        # Audio playback is only a functional test, never a listening judgment.
        first=page.locator('#item-1')
        first.get_by_label('Lặp từ (s)',exact=True).fill('0.4')
        first.get_by_label('đến (s)',exact=True).fill('0.8')
        first.locator('audio').first.evaluate("a=>{window.loopSeeks=0;a.addEventListener('seeked',()=>{if(a.currentTime<0.45)window.loopSeeks++});}")
        first.get_by_role('button',name='Nghe A',exact=True).click()
        page.wait_for_function("window.loopSeeks>=2",timeout=15000)
        first.get_by_role('button',name='Nghe B',exact=True).click()
        page.wait_for_function("(()=>{const a=document.querySelectorAll('#item-1 audio');return a[0].paused&&!a[1].paused&&a[1].currentTime>=0.4&&a[1].currentTime<=0.8})()",timeout=5000)
        page.locator('#stop').click()
        assert page.locator('audio').evaluate_all('xs=>xs.every(x=>x.paused)')
        checks.append('audio_load_loop_switch_and_stop')
        first.get_by_label('Phiên bản tốt hơn',exact=True).select_option('tie')
        first.get_by_role('button',name='Lưu đánh giá mục 1',exact=True).click()
        second=page.locator('#item-2')
        second.get_by_label('X trùng',exact=True).select_option('A')
        second.get_by_role('button',name='Lưu đánh giá mục 2',exact=True).click()
        third=page.locator('#item-3');ratings=third.get_by_label('Chất lượng 0–100',exact=True)
        assert ratings.count()==3
        for i in range(ratings.count()):ratings.nth(i).fill('50')
        third.get_by_label('E5 Click/crackle/buzz',exact=True).first.select_option('1')
        third.get_by_role('button',name='Lưu đánh giá mục 3',exact=True).click()
        assert 'Điền thời điểm lỗi hợp lệ' in page.locator('#notice').inner_text()
        checks.append('error_timestamp_required')
        third.get_by_label('Lỗi rõ nhất tại (s)',exact=True).first.fill('1.25')
        third.get_by_label('Ghi chú',exact=True).first.fill('=1+1,"quote"\nfixture only')
        third.get_by_role('button',name='Lưu đánh giá mục 3',exact=True).click()
        assert '3/3 mục đã lưu' in page.locator('#saved').inner_text()
        page.reload()
        assert '3/3 mục đã lưu' in page.locator('#saved').inner_text()
        assert page.locator('#item-3').get_by_label('Lỗi rõ nhất tại (s)',exact=True).first.input_value()=='1.25'
        checks.append('answers_survive_offline_reload')
        with page.expect_download() as pending:page.locator('#export').click()
        download=pending.value;assert '_DRY_RUN.csv' in download.suggested_filename
        csv_path=out/'browser-export-DRY_RUN.csv';download.save_as(csv_path)
        with csv_path.open(encoding='utf-8-sig',newline='') as stream:rows=list(csv.DictReader(stream))
        assert len(rows)==5 and {r['dry_run'] for r in rows}=={'1'}
        assert {r['mode'] for r in rows}=={'AB','ABX','MUSHRA-lite'}
        assert {r['listener'] for r in rows}=={'DRY_RUN'}
        flagged=[r for r in rows if r['E5']=='1'];assert len(flagged)==1
        assert flagged[0]['worst_time_s']=='1.25' and flagged[0]['region']=='0–20'
        assert flagged[0]['comment']=='\'=1+1,"quote"\nfixture only'
        checks.append('real_csv_download_schema_and_escaping')
        assert not errors,errors
        assert not set(requests)-{'file','data','blob'},set(requests)
        checks.append('no_network_or_javascript_errors')
        page.screenshot(path=str(out/'browser.png'),full_page=True)
        version=browser.version;context.close();browser.close()
    result=dict(status='COMPLETE_OFFLINE_BROWSER_ACCEPTANCE',checks=checks,n_checks=len(checks),
        archive_sha256=spec['archive_sha256'],html_sha256=sha(public/'index.html'),
        csv_sha256=sha(csv_path),csv_rows=len(rows),browser_version=version,
        playwright_version=importlib.metadata.version('playwright'),offline=True,dry_run=True,
        listener_responses=0,page_errors=errors,request_schemes=sorted(set(requests)),
        wall_s=time.perf_counter()-started,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
