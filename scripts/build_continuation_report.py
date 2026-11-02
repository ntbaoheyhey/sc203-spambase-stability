"""Append actual continuation evidence to the report, retaining pilot findings."""
import csv,json,runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def table(rows,columns):
    return '\n'.join('| '+' | '.join(str(row[c]) for c in columns)+' |' for row in rows)


def main():
    runpy.run_path(str(ROOT/'scripts/build_manuscript.py'), run_name='__main__')
    run=ROOT/'results/v2/order-validation-20261102'
    if not json.loads((run/'run.json').read_text())['completed']:raise ValueError('Order experiment incomplete')
    key=ROOT/'results/v2/keyboards-control-20261102';kr=json.loads((key/'run.json').read_text())
    summaries=list(csv.DictReader((run/'analysis/summary.csv').open()));selected=[r for r in summaries if r['condition']=='ALL']
    rows=[{'contrast':r['contrast'],'mean':f"{float(r['mean_delta_db']):+.6f}",'positive':r['improved_clips']+'/12','range':f"[{float(r['minimum_delta_db']):+.6f}, {float(r['maximum_delta_db']):+.6f}]"} for r in selected]
    measurements=list(csv.DictReader((key/'measurements.csv').open()))
    keytable=[{'method':r['method'],'rms':f"{float(r['rms_dbfs']):.6f}",'si_sdr':('Không áp dụng' if r['method']=='target' else f"{float(r['si_sdr_db']):+.6f}"),'peak':f"{float(r['peak']):.8f}"} for r in measurements]
    body='''\n## Bổ sung kiểm tra ID và nguồn dữ liệu\n\nLượt tiếp tục đã trích ID từ thư mục Artist|Title của RawStems và official roster MSRKit, không suy từ hash audio. Sáu archive hiện có 489 thư mục bài chứa 3889 raw vocal tracks; roster ghi 444 train và49 test, archive đối chiếu được440 train và đủ49 test, không trùng ID chính thức. Tuy nhiên20 dòng pilot vẫn chưa ánh xạ về bài gốc. Kiểm tra disjoint trả FAIL vì missing IDs, không báo hai tập rỗng là không trùng. Test xác nhận chưa mở. Nguồn: results/v2/song-ids-20261102/pilot_clip_to_song.csv và rawstems_vocal_tracks.csv; docs/SONG_IDS.md ghi URL và lệnh.\n\nNguồn mở rộng đã kiểm kê gồm3250 cặp MSRBench vocals (250 source clips qua13 điều kiện),141 challenge vocals có target,1000 synthetic vocals pairs trong RawStems,489 bài RawStems gốc,235 UUID vocals MoisesDB từ benchmark chính thức,150 tracks MUSDB18-HQ theo release,64 vocal songs MedleyDB V1 và29 V2 theo metadata/roster,149 metadata vocals MUSDB25. Không cộng các nguồn trùng bài và không coi processed MSS stems là dry MSR ground truth. License/khả năng truy cập/giới hạn từng nguồn ở docs/VOCAL_SOURCES.md và source-catalog-20261102/vocal_song_catalog.csv. Chưa đủ15 bài xác minh cho cohort hiện tại. Power mô phỏng theo bài chưa chạy; với tối đa4 bài của pilot non-blind, p nhỏ nhất của Wilcoxon exact hai phía là0,125 nên không thể đạt alpha0,05 ngay cả trước Holm. Đây là giới hạn độ phân giải kiểm định, không phải N_power được ước lượng từ test.\n\n## Bổ sung ablation đảo thứ tự đã chạy\n\nĐã chạy36 output CPU mới trên đủ12 validation clips: D(S(x)), S(R(x)), D(S(R(x))). Đối chứng base/pre/post/full dùng48 WAV pilot đã lưu, tính lại SI-SDR khớp số cũ trong1e-6. Commit giao thức trước inference là20bd693; checkpoint, chunk5s, overlap50%,fp32,4threads và guard10dB giữ nguyên. R trên mixture là stress test ngoài phân phối của dereverb vocals. Không chạy test, không chọn nhánh theo điểm để thay cấu hình xác nhận.\n\nBảng2. Chênh lệch SI-SDR của mọi contrast đã khai báo, đơn vị dB; mean theo12 clip, không phải12 bài. Source: order-validation-20261102/analysis/summary.csv.\n\n| Contrast | Mean dB | Clip tăng | Min đến max dB |\n|---|---:|---:|---|\n'''+table(rows,['contrast','mean','positive','range'])+'''\n\n![Ablation đảo thứ tự](../results/v2/order-validation-20261102/analysis/order_changes.png)\n\nHình4. Ba contrast thứ tự trên từng clip validation; trục ngang Δ SI-SDR dB, trục dọc ID clip. Không suy luận significance theo bài khi IDs chưa xác minh. Nguồn: analysis/paired_deltas.csv.\n\n## Bổ sung nguyên nhân ca xấu và kiểm tra keyboards\n\nPhân rã215_DT0: pre−base chỉ−0,006648dB, post−base−11,458911dB, full−pre−11,438436dB. Với clip này, mức giảm đi cùng dereverb sau tách, không phải denoise trước tách. Zero-lag correlation giảm0,150355→0,040688; năng lượng chiếu target giảm241,689→3,186 mạnh hơn phần dư10449,404→1921,092. SNR tăng4,901932dB và LSD giảm0,140430dB, nên không diễn giải thành chất lượng nghe giảm tương ứng. RMS giảm7,447543dB dưới guard10dB nên guard không kích hoạt. Dải2–8kHz và8–22,05kHz bị suy giảm công suất/tương quan pha. Đây là bằng chứng về module và waveform, chưa phân biệt chắc mất backing vocals với thay đổi room/phase; không shift tín hiệu hoặc sửa metric. Nguồn: failure-diagnostics-20261102/contrasts.csv, metrics.csv, bands.csv.\n\nUpstream hỗ trợ keyboards: ans.py chọn key_mss, config target_stem Kbs và code chuyển head index5. Positive control validation chọn trước filename đầu tiên, Keyboards/target/0.flac, có tín hiệu. Đã chạy trực tiếp key_mss và denoise→key_mss, không thay file demo.\n\nBảng3. Keyboard control validation, SI-SDR dB và RMS dBFS; target tự so với nó chỉ là mốc phép đo, không phải model. Source: keyboards-control-20261102/measurements.csv.\n\n| Control | RMS dBFS | SI-SDR dB | Peak |\n|---|---:|---:|---:|\n'''+table(keytable,['method','rms','si_sdr','peak'])+'''\n\nChưa có reference keyboards được xác minh cho chính demo nb_Vocals_054. Kiểm189 keyboard-mixture LFS entries không tìm thấy encoded file trùng input; chỉ dùng cho exact-file lookup, không suy song ID. Không loại trừ cùng PCM khác encoding. Control không chứng minh keyboards vắng mặt hay phục hồi đúng trong demo. Keyboards demo vẫn−102,309422dBFS và giới hạn này chưa giải quyết.\n\n## Trạng thái thực hiện sau bổ sung\n\nĐÃ CHẠY: đối chiếu metadata/roster/license,12clip đảo thứ tự CPU, diagnostic215_DT0 và keyboard validation control, tests/lint/coverage, cập nhật bảng/hình. BỊ CHẶN: song identity của cohort hiện tại và xác nhận không trùng bài; test xác nhận chỉ được mở khi mục này PASS cùng các điều kiện prereg. CHƯA CHẠY: test xác nhận, gate fit/eval theo bài, power mô phỏng theo bài, GPU notebook, train/fine-tune, ba demo và nghiên cứu nghe. Không tuyên bố DONE khi final_check còn FAIL.\n'''
    body = body.replace('## Bổ sung nguyên nhân ca xấu', 'Reverse_full so với full có mean +0,093641 dB nhưng median −0,026464 dB và chỉ 4/12 clip tăng; so với base vẫn −1,206893 dB, chỉ 2/12 tăng. Không coi đây là cải tiến tổng quát. Guard kích hoạt ở cả bốn DT4 trong nhánh R trước tách; post/full gốc cũng bật guard trên bốn DT4. R bị bỏ qua, nên điểm bằng nhau không chứng minh hai thứ tự tương đương khi dereverb thực sự chạy. Nguồn: timings.csv và scores.csv của validation.\n\n## Bổ sung nguyên nhân ca xấu')
    body = body.replace('Chưa có reference keyboards', 'Mẫu đối chứng tạo output không im lặng, nhưng SI-SDR trực tiếp −5,242081 dB và sau denoise −5,233779 dB vẫn âm. Điều này chứng minh adapter không luôn trả im lặng; không chứng minh chất lượng phục hồi đã đạt.\n\nChưa có reference keyboards')
    p=ROOT/'report/report.md';original=p.read_text().split('\n## Bổ sung kiểm tra ID')[0]
    original=original.replace('Trục vị trí đảo và moderator nhạc cụ chưa chạy.', 'Trục vị trí đảo đã chạy trong bổ sung validation bên dưới; moderator nhạc cụ chưa chạy.')
    original=original.replace('Chưa chạy gate, power theo bài, thứ tự đảo, đánh giá nhạc cụ mở rộng hoặc nghiên cứu nghe có hệ thống.', 'Chưa chạy gate, power theo bài, đánh giá nhạc cụ mở rộng hoặc nghiên cứu nghe có hệ thống; thứ tự đảo đã chạy ở bổ sung validation.')
    original=original.replace('Chỉ CPU inference pilot; GPU notebook chưa chạy.', 'Pilot và ablation đảo tiếp theo chạy CPU; GPU notebook chưa chạy.')
    original = original.replace('Lượt bổ sung đã chạy ba đồ thị đảo trên đúng12 clip validation, kiểm tra official song metadata và positive control keyboards; đây vẫn là thăm dò, không phải test xác nhận.\n\n', '')
    original = original.replace('## Giới thiệu và câu hỏi nghiên cứu', 'Lượt bổ sung đã chạy ba đồ thị đảo trên đúng12 clip validation, kiểm tra official song metadata và positive control keyboards; đây vẫn là thăm dò, không phải test xác nhận.\n\n## Giới thiệu và câu hỏi nghiên cứu')
    original = original.replace('mọi phân tích trong báo cáo này là hồi cứu.', 'các phân tích lại pilot là hồi cứu. Ablation mới là validation thăm dò theo bổ sung đã commit trước suy luận.')
    original = original.replace('Chưa có thí nghiệm cơ chế để chọn một nguyên nhân chắc chắn.', 'Phần bổ sung đối chiếu các nhánh và chỉ ra bước dereverb đi cùng mức giảm; cơ chế âm học sâu hơn chưa được xác nhận.')
    leading, trailing = original.split('\n## Kết luận\n', 1)
    text = leading + body + '\n## Kết luận\n' + trailing
    for before, after in {
        'và29':'và 29','overlap50%':'overlap 50%','Phân rã215':'Phân rã 215','và8–':'và 8–','điều kiện),141':'điều kiện); 141','target,1000':'target; 1.000','RawStems,489':'RawStems; 489','gốc,235':'gốc; 235','thức,150':'thức; 150','release,64':'release; 64','roster,149':'roster; 149','và49':'và 49','được440':'được 440','đủ49':'đủ 49','Tuy nhiên20':'Tuy nhiên 20',
        'gồm3250':'gồm 3.250','qua13':'qua 13','đủ15':'đủ 15','đa4':'đa 4','là0,125':'là 0,125','alpha0,05':'alpha 0,05',
        'chạy36':'chạy 36','đủ12':'đủ 12','đúng12':'đúng 12','dùng48':'dùng 48','trong1e-6':'trong 1e-6','là20bd693':'là 20bd693',
        'chunk5s':'chunk 5 s','50%,fp32,4threads':'50%, fp32, 4 threads','guard10dB':'guard 10 dB',
        'Bảng2.':'Bảng 2.','Bảng3.':'Bảng 3.','Hình4.':'Hình 4.','theo12':'theo 12','phải12':'phải 12',
        'Phân rã215_DT0':'Phân rã 215_DT0','chỉ−':'chỉ −','giảm0,':'giảm 0,','giảm241,':'giảm 241,',
        'dư10449,':'dư 10449,','tăng4,':'tăng 4,','giảm7,':'giảm 7,','Dải2–8kHz':'Dải 2–8 kHz',
        '8–22,05kHz':'8–22,05 kHz','index5':'index 5','Kiểm189':'Kiểm 189','vẫn−':'vẫn −',
        'license,12clip':'license, 12 clip','diagnostic215_DT0':'diagnostic 215_DT0',
    }.items(): text = text.replace(before, after)
    text = __import__('re').sub(r'(?<=\d)dB', ' dB', text)
    p.write_text(text)
    claims=ROOT/'report/CLAIM_SOURCES.csv';existing=list(csv.reader(claims.open()));extra=[
        ['Order validation Table2 and Figure4','results/v2/order-validation-20261102/analysis/summary.csv','all 12 clips; no song-level inference'],
        ['Keyboard control Table3','results/v2/keyboards-control-20261102/measurements.csv','preselected validation0; not demo ground truth'],
        ['Failure module attribution','results/v2/failure-diagnostics-20261102/contrasts.csv','215_DT0 unchanged metrics'],
        ['RawStems identities and candidates','results/v2/song-ids-20261102/rawstems_vocal_tracks.csv','official archive folder identity only']]
    f=claims.open('w',newline='');w=csv.writer(f);w.writerows(existing+[r for r in extra if r not in existing]);f.close()
    times=ROOT/'results/v2/verification/execution_times.csv';existing=list(csv.reader(times.open()));records=[]
    for operation,path in [('order_validation_cpu',run/'run.json'),('keyboard_control_cpu',key/'run.json'),('song_id_extraction',ROOT/'results/v2/song-ids-20261102/audit.json'),('failure_diagnostics',ROOT/'results/v2/failure-diagnostics-20261102/run.json')]:
        r=json.loads(path.read_text());records.append([operation,r['elapsed_seconds'],path.relative_to(ROOT).as_posix(),'measured wall time; validation only' if 'cpu' in operation else 'measured audit time'])
    f=times.open('w',newline='');w=csv.writer(f);w.writerows(existing[:1]+[r for r in existing[1:] if r[0] not in {x[0] for x in records}]+records);f.close()
    print('Updated report from completed validation evidence',kr['completed'])


if __name__=='__main__':main()
