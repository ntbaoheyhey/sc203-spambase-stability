"""Package the verified v3 kit for an internal operator without publishing it."""
from common import *
import io
import tarfile


ctx = launch('listening-operator-package', 'scripts/v15/package_listening_operator.py', device='local-packaging')
guard = mutex('listening-preparation')
root = OUT/'local-only/listening-kit-v3'
assert read(OUT/'listening/delivery-qa.json')['status'] == 'PASS'
assert not (root/'responses').exists()
package = read(OUT/'listening/package-v3/result.json')
for pin in package['configs'] + [package['final_ui']]:
    assert sha(pin['path']) == pin['sha256']
for pin in read(OUT/'listening/package/manifest.json')['audio_files']:
    assert sha(root/'public'/pin['file']) == pin['sha256']
dest = OUT/'listening/operator-package'
dest.mkdir()
archive = OUT/'local-only/sc203_listening_kit_v15_internal.tar.gz'
intro = '''# SC203 - bộ nghe nội bộ đã qua QA

Bản giao dùng webMUSHRA v3; chỉ dùng trong pilot nội bộ đã có đồng ý tham gia.
Chưa có điểm người nghe hoặc N chính thức. Không đưa admin/ hoặc archive này lên web.

Từ thư mục đã giải nén, xem thử bằng Python 3 (chỉ thư viện chuẩn):

    python3 serve.py --public public --responses responses --port 8765

Mở http://127.0.0.1:8765/?config=sc203_training_vi.yaml rồi lần lượt cấu hình
sc203_block1_vi.yaml và sc203_block2_vi.yaml. Đổi _vi thành _en cho tiếng Anh.
Nếu cổng đang có preview, dùng --port 8766; không khởi chạy thêm trên cùng cổng.
Mặc định từ chối lưu điểm, hiển thị rõ “Preview mode: no data saved”.

Người phụ trách chỉ thêm --collect sau khi đã có consent, lịch và mã người nghe Pxxx.
Giữ cùng mã cho hai block. Không nhập tên hoặc email. Không dùng dữ liệu synthetic
như dữ liệu người nghe. Bản gốc hướng dẫn chi tiết ở instructions/; hướng dẫn này
ưu tiên về phiên bản giao và đường dẫn chạy.

Phân tích sau pilot (cần numpy và scipy):

    python3 admin/import_sessions.py --sessions responses --mapping admin/mapping.json --output imported
    python3 admin/analyze.py --help

Kiểm screening trước phân tích primary; nếu không có người hợp lệ thì không tạo
primary.csv. Phiếu đồng ý, chú ý và kế hoạch pilot/power nằm trong instructions/.

Hai mươi bốn clip chính và hai clip luyện tập; sáu điều kiện mỗi clip.
FixedBlend alpha0 trùng Copy; Loudness_DSP gần trùng sau loudness matching.
Đây là các control đã khóa. Không có M3 predictor hoặc Apollo trong bộ nghe.
Audio là PCM24 stereo44100, đoạn giây10-20, cân loudness theo protocol.
Giấy phép nguồn/ứng dụng giữ trong bộ; việc chia sẻ công khai không thuộc phạm vi.
'''
entries = []
with tarfile.open(archive, 'x:gz', compresslevel=5) as output:
    for path in sorted(root.rglob('*')):
        stop()
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        assert not path.is_symlink()
        relative = path.relative_to(root)
        assert 'responses' not in relative.parts
        output.add(path, arcname=str(Path('sc203-listening-kit')/relative), recursive=False)
        entries.append({'file':str(relative), 'sha256':sha(path), 'bytes':path.stat().st_size})
    data = intro.encode()
    info = tarfile.TarInfo('sc203-listening-kit/OPERATOR_README.md')
    info.size = len(data)
    output.addfile(info, io.BytesIO(data))
    entries.append({'file':'OPERATOR_README.md','sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
with tarfile.open(archive, 'r:gz') as source:
    files = {member.name:member for member in source.getmembers() if member.isfile()}
    assert len(files) == len(entries)
    for entry in entries:
        name = 'sc203-listening-kit/' + entry['file']
        data = source.extractfile(files[name]).read()
        assert len(data) == entry['bytes'] and hashlib.sha256(data).hexdigest() == entry['sha256']
put(dest/'manifest.json', {'utc':now(), 'files':entries, 'archive':artifact(archive)})
put(dest/'result.json', {'utc':now(), 'status':'PASS', 'archive':dict(artifact(archive),bytes=archive.stat().st_size),
    'manifest':artifact(dest/'manifest.json'), 'files_verified':len(entries), 'audio_files':156,
    'no_human_responses':True, 'public_upload':False, 'source_package':artifact(OUT/'listening/package-v3/result.json'),
    'delivery_qa':artifact(OUT/'listening/delivery-qa.json')})
(dest/'OPERATOR_README.md').write_text(intro)
record(ctx, 'v15_listening_operator_package', list(dest.iterdir()))
print(json.dumps({'status':'PASS','archive':str(archive),'files':len(entries),'bytes':archive.stat().st_size}))
