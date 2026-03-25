# ================================================
# TMOV - Web xem phim (1 FILE DUY NHẤT)
# Đã thêm Popup "CHAN BỐ M ĐÊ" khi vào web
# ================================================

from flask import Flask, request, render_template_string, redirect
import requests
import socket
import threading
import time
import os

app = Flask(__name__)
BASE_API = "https://vsmov.com/api"

NGROK_TOKEN = "3BRXurnfEqhbwllAWIQP5ffIU0A_7NEAva14ZcdWLGucLjPS7"   # ← thay token mới nếu cần

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def run_ngrok():
    print("\n🚀 Đang khởi động Ngrok...")
    try:
        cmd = f'start "NGROK" cmd /k "ngrok http 5000 --authtoken {NGROK_TOKEN}"'
        os.system(cmd)
        print("✅ Đã mở cửa sổ Ngrok!")
        time.sleep(6)
    except Exception as e:
        print("❌ Lỗi Ngrok:", e)

# ====================== TEMPLATE HTML (ĐÃ THÊM POPUP) ======================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} | TMOV</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css" rel="stylesheet">
    <style>
        body { background: #0a0a0a; color: #fff; font-family: 'Segoe UI', sans-serif; }
        .navbar { background: linear-gradient(90deg, #1a1a1a, #2c2c2c) !important; }
        .brand { font-size: 2.2rem; font-weight: 900; letter-spacing: -1px; }
        .card { background: #1a1a1a; border: none; transition: all 0.3s; }
        .card:hover { transform: scale(1.05); box-shadow: 0 0 20px rgba(220,53,69,0.6); }
        .poster { height: 220px; object-fit: cover; border-radius: 12px; }
        @media (min-width: 768px) { .poster { height: 300px; } }

        .pagination .page-item .page-link {
            background: #1f1f1f; color: #ccc; border: none; margin: 0 4px; border-radius: 50%;
            width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;
            font-weight: 600;
        }
        .pagination .page-item.active .page-link {
            background: #0d6efd; color: white; font-weight: bold;
        }
        .pagination .page-item .page-link:hover { background: #333; color: white; }

        /* Popup Style */
        #chanPopup {
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0, 0, 0, 0.9);
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 9999;
        }
        .popup-content {
            background: #1f1f1f;
            padding: 40px 60px;
            border-radius: 15px;
            text-align: center;
            border: 3px solid #dc3545;
            box-shadow: 0 0 30px rgba(220, 53, 69, 0.8);
            max-width: 90%;
        }
        .popup-content h1 {
            color: #dc3545;
            font-size: 2.8rem;
            margin-bottom: 20px;
        }
        .close-btn {
            margin-top: 25px;
            padding: 12px 30px;
            font-size: 1.1rem;
        }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark sticky-top">
        <div class="container">
            <a class="navbar-brand d-flex align-items-center brand text-danger" href="/">
                <span class="me-2 fs-1">🎞️</span> TMOV
            </a>

            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>

            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item"><a class="nav-link" href="/">Trang chủ</a></li>
                    <li class="nav-item"><a class="nav-link" href="/danh-sach?type=single">Phim lẻ</a></li>
                    <li class="nav-item"><a class="nav-link" href="/danh-sach?type=series">Phim bộ</a></li>
                </ul>

                <a href="/the-loai" class="btn btn-outline-light me-3">
                    <i class="fas fa-tags"></i> Thể loại
                </a>

                <form class="d-flex" action="/tim-kiem" method="get">
                    <input class="form-control me-2" type="text" name="keyword" placeholder="Tìm phim..." value="{{ request.args.get('keyword','') }}">
                    <button class="btn btn-danger"><i class="fas fa-search"></i></button>
                </form>
            </div>
        </div>
    </nav>

    <div class="container py-4">
        {{ content|safe }}
    </div>

    <!-- Popup CHAN BỐ M ĐÊ -->
    <div id="chanPopup">
        <div class="popup-content">
            <h1>CHAN BỐ M ĐÊ !!!</h1>
            <button onclick="closePopup()" class="btn btn-danger close-btn">OK, ĐÃ HIỂU</button>
        </div>
    </div>

    <!-- Player Modal -->
    <div class="modal fade" id="playerModal" tabindex="-1" data-bs-backdrop="static">
        <div class="modal-dialog modal-xl">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="modalTitle">Đang phát phim...</h5>
                    <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" onclick="closePlayer()"></button>
                </div>
                <div class="modal-body p-0">
                    <iframe id="playerFrame" width="100%" height="640" frameborder="0" allowfullscreen allow="autoplay"></iframe>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Hiển thị popup khi vào web
        window.onload = function() {
            document.getElementById('chanPopup').style.display = 'flex';
        };

        function closePopup() {
            document.getElementById('chanPopup').style.display = 'none';
        }

        function playEpisode(url, title) {
            document.getElementById('modalTitle').innerHTML = '🎥 ' + title;
            document.getElementById('playerFrame').src = url;
            new bootstrap.Modal(document.getElementById('playerModal')).show();
        }
        function closePlayer() {
            document.getElementById('playerFrame').src = '';
        }
    </script>
</body>
</html>
"""

# ====================== Các route khác giữ nguyên ======================
# (Trang chủ, thể loại, tìm kiếm, danh sách, chi tiết phim...)

@app.route('/')
def home():
    page = request.args.get('page', 1, type=int)
    try:
        r = requests.get(f"{BASE_API}/danh-sach?type=series&page={page}&limit=48", timeout=15)
        data = r.json()
        items = data.get("items", [])
        total_pages = data.get("pagination", {}).get("totalPages", 10)
        
        def sort_key(item):
            name = item.get("name", "")
            year = int(item.get("year", 0)) if str(item.get("year", "")).isdigit() else 0
            ep = str(item.get("episode_current", "")).lower()
            has_episode = bool(ep) and ("tập" in ep or "tap" in ep or ep.isdigit() or "full" in ep)
            priority = 1000 if has_episode else 0
            return (priority, year, name)
        
        items = sorted(items, key=sort_key, reverse=True)
        
    except:
        items = []
        total_pages = 1

    cards = ''.join(f'''
        <div class="col-6 col-sm-4 col-md-3 col-lg-2 mb-4">
            <a href="/phim/{item.get("slug","")}" class="text-decoration-none">
                <div class="card h-100">
                    <img src="{item.get("thumb_url","")}" class="card-img-top poster" alt="{item.get("name","")}">
                    <div class="card-body p-2 text-center">
                        <h6 class="text-white mb-1 text-truncate">{item.get("name","")}</h6>
                        <small class="text-muted">{item.get("year","")}</small>
                    </div>
                </div>
            </a>
        </div>
    ''' for item in items)

    pagination = '<nav><ul class="pagination justify-content-center mt-4">'
    pagination += f'<li class="page-item"><a class="page-link" href="/?page={max(1, page-1)}">‹</a></li>'
    for p in range(max(1, page-2), min(total_pages+1, page+3)):
        active = 'active' if p == page else ''
        pagination += f'<li class="page-item {active}"><a class="page-link" href="/?page={p}">{p}</a></li>'
    if page + 2 < total_pages:
        pagination += '<li class="page-item disabled"><a class="page-link">...</a></li>'
        pagination += f'<li class="page-item"><a class="page-link" href="/?page={total_pages}">{total_pages}</a></li>'
    pagination += f'<li class="page-item"><a class="page-link" href="/?page={min(total_pages, page+1)}">›</a></li>'
    pagination += '</ul></nav>'

    content = f'''
    <h1 class="text-center mb-5 text-danger"><i class="fas fa-fire"></i> PHIM MỚI CẬP NHẬT - Trang {page}</h1>
    <div class="row g-3">{cards}</div>
    {pagination}
    '''
    return render_template_string(HTML_TEMPLATE, title="TMOV - Trang chủ", content=content)

# ====================== TRANG THỂ LOẠI ======================
@app.route('/the-loai')
def the_loai():
    genre = request.args.get('genre')
    page = request.args.get('page', 1, type=int)
    
    if not genre:
        genre_list = [
            {'slug': 'hanh-dong', 'name': 'Hành Động', 'img': 'https://images.unsplash.com/photo-1626814026160-2237a95fc5a0?q=80&w=800'},
            {'slug': 'tinh-cam', 'name': 'Tình Cảm', 'img': 'https://images.unsplash.com/photo-1518709268805-4e9042af2176?q=80&w=800'},
            {'slug': 'kinh-di', 'name': 'Kinh Dị', 'img': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?q=80&w=800'},
            {'slug': 'hai-huoc', 'name': 'Hài Hước', 'img': 'https://images.unsplash.com/photo-1489599849927-8ee91ac1e9d7?q=80&w=800'},
            {'slug': 'vo-thuat', 'name': 'Võ Thuật', 'img': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?q=80&w=800'},
            {'slug': 'anime', 'name': 'Anime', 'img': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?q=80&w=800'},
            {'slug': 'khoa-hoc-vien-tuong', 'name': 'Khoa Học Viễn Tưởng', 'img': 'https://images.unsplash.com/photo-1446776709463-1f0d3c5b1c0a?q=80&w=800'},
            {'slug': 'phieu-luu', 'name': 'Phiêu Lưu', 'img': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?q=80&w=800'}
        ]
        
        cards = ''.join(f'''
            <div class="col-6 col-md-4 col-lg-3 mb-4">
                <a href="/the-loai?genre={g['slug']}" class="text-decoration-none">
                    <div class="card h-100 overflow-hidden">
                        <img src="{g['img']}" class="card-img-top" style="height: 200px; object-fit: cover;" alt="{g['name']}">
                        <div class="card-body text-center bg-dark">
                            <h5 class="text-danger mb-0">{g['name']}</h5>
                        </div>
                    </div>
                </a>
            </div>
        ''' for g in genre_list)
        
        content = f'''
        <h1 class="text-center mb-5 text-danger"><i class="fas fa-tags"></i> Chọn Thể Loại Phim</h1>
        <div class="row g-4">{cards}</div>
        '''
        return render_template_string(HTML_TEMPLATE, title="TMOV - Thể Loại", content=content)

    genre_name = {
        'hanh-dong': 'Hành Động', 'tinh-cam': 'Tình Cảm', 'kinh-di': 'Kinh Dị',
        'hai-huoc': 'Hài Hước', 'vo-thuat': 'Võ Thuật', 'anime': 'Anime',
        'khoa-hoc-vien-tuong': 'Khoa Học Viễn Tưởng', 'phieu-luu': 'Phiêu Lưu'
    }.get(genre, 'Thể Loại')

    try:
        r = requests.get(f"{BASE_API}/danh-sach?genre={genre}&page={page}&limit=48", timeout=15)
        data = r.json()
        items = data.get("items", [])
        total_pages = data.get("pagination", {}).get("totalPages", 5)
    except:
        items = []
        total_pages = 1

    cards = ''.join(f'''
        <div class="col-6 col-sm-4 col-md-3 col-lg-2 mb-4">
            <a href="/phim/{item.get("slug","")}" class="text-decoration-none">
                <div class="card h-100">
                    <img src="{item.get("thumb_url","")}" class="card-img-top poster" alt="{item.get("name","")}">
                    <div class="card-body p-2 text-center">
                        <h6 class="text-white mb-1 text-truncate">{item.get("name","")}</h6>
                    </div>
                </div>
            </a>
        </div>
    ''' for item in items)

    pagination = '<nav><ul class="pagination justify-content-center mt-4">'
    pagination += f'<li class="page-item"><a class="page-link" href="/the-loai?genre={genre}&page={max(1, page-1)}">‹</a></li>'
    for p in range(max(1, page-2), min(total_pages+1, page+3)):
        active = 'active' if p == page else ''
        pagination += f'<li class="page-item {active}"><a class="page-link" href="/the-loai?genre={genre}&page={p}">{p}</a></li>'
    if page + 2 < total_pages:
        pagination += '<li class="page-item disabled"><a class="page-link">...</a></li>'
        pagination += f'<li class="page-item"><a class="page-link" href="/the-loai?genre={genre}&page={total_pages}">{total_pages}</a></li>'
    pagination += f'<li class="page-item"><a class="page-link" href="/the-loai?genre={genre}&page={min(total_pages, page+1)}">›</a></li>'
    pagination += '</ul></nav>'

    content = f'''
    <h1 class="text-center mb-5 text-danger">🎬 {genre_name}</h1>
    <div class="row g-3">{cards}</div>
    {pagination}
    '''
    return render_template_string(HTML_TEMPLATE, title=f"TMOV - {genre_name}", content=content)

# Các route khác giữ nguyên (tim-kiem, danh-sach, phim/<slug>)
@app.route('/tim-kiem')
def tim_kiem():
    keyword = request.args.get('keyword', '').strip()
    if not keyword: return redirect('/')
    try:
        r = requests.get(f"{BASE_API}/tim-kiem?keyword={keyword}&limit=36", timeout=15)
        items = r.json().get("items", [])
    except:
        items = []
    cards = ''.join(f'''
        <div class="col-6 col-sm-4 col-md-3 col-lg-2 mb-4">
            <a href="/phim/{item.get("slug","")}" class="text-decoration-none">
                <div class="card h-100">
                    <img src="{item.get("thumb_url","")}" class="card-img-top poster" alt="{item.get("name","")}">
                    <div class="card-body p-2 text-center">
                        <h6 class="text-white text-truncate">{item.get("name","")}</h6>
                    </div>
                </div>
            </a>
        </div>
    ''' for item in items)
    content = f'''
    <h2 class="text-center mb-4">Kết quả tìm kiếm: <span class="text-danger">"{keyword}"</span></h2>
    <div class="row g-3">{cards if cards else '<p class="text-center text-warning">Không tìm thấy phim nào!</p>'}</div>
    '''
    return render_template_string(HTML_TEMPLATE, title=f"Tìm: {keyword}", content=content)

@app.route('/danh-sach')
def danh_sach():
    typ = request.args.get('type', 'single')
    page = request.args.get('page', 1, type=int)
    try:
        r = requests.get(f"{BASE_API}/danh-sach?type={typ}&page={page}&limit=24", timeout=15)
        data = r.json()
        items = data.get("items", [])
        total_pages = data.get("pagination", {}).get("totalPages", 1)
    except:
        items = []
        total_pages = 1
    cards = ''.join(f'''
        <div class="col-6 col-sm-4 col-md-3 col-lg-2 mb-4">
            <a href="/phim/{item.get("slug","")}" class="text-decoration-none">
                <div class="card h-100">
                    <img src="{item.get("thumb_url","")}" class="card-img-top poster" alt="{item.get("name","")}">
                    <div class="card-body p-2 text-center">
                        <h6 class="text-white mb-1">{item.get("name","")}</h6>
                        <small class="text-muted">{item.get("year","")}</small>
                    </div>
                </div>
            </a>
        </div>
    ''' for item in items)
    pagination = '<nav><ul class="pagination justify-content-center mt-4">'
    pagination += f'<li class="page-item"><a class="page-link" href="/danh-sach?type={typ}&page={max(1, page-1)}">‹</a></li>'
    for p in range(max(1, page-2), min(total_pages+1, page+3)):
        active = 'active' if p == page else ''
        pagination += f'<li class="page-item {active}"><a class="page-link" href="/danh-sach?type={typ}&page={p}">{p}</a></li>'
    pagination += f'<li class="page-item"><a class="page-link" href="/danh-sach?type={typ}&page={min(total_pages, page+1)}">›</a></li>'
    pagination += '</ul></nav>'
    title_text = "Phim Lẻ" if typ == "single" else "Phim Bộ"
    content = f'''
    <h1 class="text-center mb-4">{title_text}</h1>
    <div class="row g-3">{cards}</div>
    {pagination}
    '''
    return render_template_string(HTML_TEMPLATE, title=title_text, content=content)

@app.route('/phim/<slug>')
def phim_detail(slug):
    try:
        r = requests.get(f"{BASE_API}/phim/{slug}", timeout=15)
        data = r.json()
        movie = data.get("movie", {})
        episodes = data.get("episodes", [])
    except:
        return "<h1 class='text-center text-danger mt-5'>Lỗi tải phim!</h1>"
    episode_html = ""
    for server in episodes:
        server_name = server.get("server_name", "Server")
        server_data = server.get("server_data", [])
        if server_data:
            episode_html += f'<h5 class="mt-4 text-info">{server_name}</h5><div class="d-flex flex-wrap gap-2">'
            for ep in server_data:
                name = ep.get("name", "1")
                link = ep.get("link_embed", "#")
                episode_html += f'''
                <button onclick="playEpisode('{link}', '{movie.get("name","")} - Tập {name}')"
                        class="episode-btn btn btn-sm px-3 py-2">Tập {name}</button>
                '''
            episode_html += '</div>'
    actors = ", ".join(movie.get("actor", [])[:10]) or "Đang cập nhật"
    categories = ", ".join([c.get("name","") for c in movie.get("category", [])])
    content = f'''
    <div class="row">
        <div class="col-md-4 text-center">
            <img src="{movie.get("thumb_url","")}" class="img-fluid rounded shadow" style="max-height:520px;">
        </div>
        <div class="col-md-8">
            <h2 class="text-danger">{movie.get("name","")} <span class="badge bg-success">{movie.get("quality","HD")}</span></h2>
            <p class="lead">{movie.get("origin_name","")} ({movie.get("year","")})</p>
            <p><strong>Nội dung:</strong> {movie.get("content","Đang cập nhật...")}</p>
            <p><strong>Thể loại:</strong> {categories}</p>
            <p><strong>Diễn viên:</strong> {actors}</p>
            <p><strong>Trạng thái:</strong> {movie.get("episode_current","")}</p>
            <h4 class="mt-5 text-warning">📺 Danh sách tập</h4>
            {episode_html or '<p class="text-warning">Chưa có tập phim.</p>'}
        </div>
    </div>
    '''
    return render_template_string(HTML_TEMPLATE, title=movie.get("name","TMOV"), content=content)

# ====================== CHẠY SERVER (ĐÃ SỬA CHO RENDER) ======================
if __name__ == '__main__':
    local_ip = get_local_ip()
    print("="*90)
    print("🚀 TMOV đang chạy locally!")
    print(f"📍 Local: http://{local_ip}:5000")
    print("="*90)
    app.run(host='0.0.0.0', port=5000, debug=False)