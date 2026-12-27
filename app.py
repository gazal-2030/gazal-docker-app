import os
import platform
import socket
import time
from datetime import datetime, timezone
from flask import Flask, jsonify, redirect, render_template_string, request, url_for

app = Flask(__name__)

START_TIME = time.time()

# سجل تفاعلي داخل ذاكرة الحاوية لاختبار الاستجابة الديناميكية
CONTAINER_LOGS = [
    {
        "id": 1,
        "title": "تشغيل حاوية Docker بنجاح على Render",
        "author": "غزل - GZ2026",
        "tag": "Docker",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
]


def get_uptime_str() -> str:
    elapsed = int(time.time() - START_TIME)
    hours, rem = divmod(elapsed, 3600)
    minutes, seconds = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def get_runtime_info() -> dict:
    return {
        "hostname": socket.gethostname(),
        "python_version": platform.python_version(),
        "os_info": f"{platform.system()} {platform.release()}",
        "port": os.environ.get("PORT", "10000"),
        "service_name": os.environ.get("RENDER_SERVICE_NAME", "gazal-docker-app"),
        "git_branch": os.environ.get("RENDER_GIT_BRANCH", "main"),
        "git_commit": os.environ.get("RENDER_GIT_COMMIT", "local-build")[:8],
        "region": os.environ.get("RENDER_REGION", "cloud-container"),
        "server_time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "uptime": get_uptime_str(),
        "is_docker": os.path.exists("/.dockerenv"),
    }


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gazal Docker Cloud — Render</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #070d19;
            --surface: #10192d;
            --surface-soft: #17233c;
            --border: rgba(148, 163, 184, 0.16);
            --text: #f1f5f9;
            --muted: #94a3b8;
            --docker: #0ea5e9;
            --docker-hover: #0284c7;
            --green: #10b981;
            --purple: #a78bfa;
            --amber: #f59e0b;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Tajawal', system-ui, -apple-system, sans-serif;
            background: radial-gradient(circle at top left, #0c2a4d 0%, var(--bg) 52%);
            color: var(--text);
            min-height: 100vh;
            padding: 24px 16px 48px;
            line-height: 1.65;
        }
        .container { max-width: 1120px; margin: 0 auto; }
        .topbar {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 20px 24px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 14px;
            margin-bottom: 18px;
        }
        .brand h1 { font-size: 1.45rem; font-weight: 800; color: #fff; }
        .brand p { font-size: 0.92rem; color: var(--muted); margin-top: 2px; }
        .pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 7px 14px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 700;
            background: rgba(14, 165, 233, 0.14);
            color: #38bdf8;
            border: 1px solid rgba(14, 165, 233, 0.38);
        }
        .pill .dot {
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #10b981;
            box-shadow: 0 0 8px #10b981;
        }
        .grid-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 14px;
            margin-bottom: 18px;
        }
        .stat-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 16px 18px;
        }
        .stat-label { font-size: 0.82rem; color: var(--muted); }
        .stat-val {
            font-size: 1.15rem;
            font-weight: 800;
            color: #fff;
            margin-top: 5px;
            direction: ltr;
            text-align: right;
            word-break: break-all;
        }
        .stat-val.cyan { color: #38bdf8; }
        .stat-val.green { color: #34d399; }
        .stat-val.purple { color: #c4b5fd; }
        .layout {
            display: grid;
            grid-template-columns: 360px 1fr;
            gap: 18px;
            align-items: start;
        }
        @media (max-width: 880px) {
            .layout { grid-template-columns: 1fr; }
        }
        .panel {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 18px;
        }
        .panel h2 {
            font-size: 1.08rem;
            color: #fff;
            margin-bottom: 14px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .field { margin-bottom: 12px; }
        .field label {
            display: block;
            font-size: 0.85rem;
            color: var(--muted);
            margin-bottom: 5px;
        }
        input, select {
            width: 100%;
            background: var(--surface-soft);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 10px 12px;
            color: var(--text);
            font-family: inherit;
            font-size: 0.92rem;
            outline: none;
        }
        input:focus, select:focus { border-color: var(--docker); }
        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
            border: none;
            border-radius: 10px;
            padding: 10px 16px;
            font-family: inherit;
            font-size: 0.92rem;
            font-weight: 700;
            cursor: pointer;
            text-decoration: none;
            transition: opacity 0.2s;
        }
        .btn:hover { opacity: 0.9; }
        .btn-primary { width: 100%; background: var(--docker); color: #041c2c; }
        .btn-outline {
            background: rgba(56, 189, 248, 0.12);
            color: #7dd3fc;
            border: 1px solid rgba(56, 189, 248, 0.35);
            font-size: 0.84rem;
            padding: 7px 12px;
        }
        .log-list { display: flex; flex-direction: column; gap: 10px; }
        .log-item {
            background: var(--surface-soft);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 14px;
        }
        .log-head {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            gap: 8px;
            margin-bottom: 6px;
        }
        .log-title { font-weight: 700; color: #fff; font-size: 0.98rem; }
        .badge {
            font-size: 0.76rem;
            padding: 3px 10px;
            border-radius: 999px;
            background: rgba(14, 165, 233, 0.16);
            color: #7dd3fc;
            border: 1px solid rgba(14, 165, 233, 0.32);
        }
        .badge.amber {
            background: rgba(245, 158, 11, 0.15);
            color: #fcd34d;
            border-color: rgba(245, 158, 11, 0.32);
        }
        .log-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            align-items: center;
            font-size: 0.8rem;
            color: var(--muted);
        }
        .api-box {
            background: #091120;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 14px;
            margin-top: 12px;
            direction: ltr;
            text-align: left;
            font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
            font-size: 0.82rem;
            color: #7dd3fc;
            overflow-x: auto;
            white-space: pre-wrap;
        }
        .api-actions { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
        footer {
            text-align: center;
            margin-top: 16px;
            font-size: 0.82rem;
            color: var(--muted);
        }
    </style>
</head>
<body>
<div class="container">
    <header class="topbar">
        <div class="brand">
            <h1>Gazal Docker Cloud</h1>
            <p>تطبيق ويب مبني بـ Python (Flask + Gunicorn) ويعمل داخل حاوية Docker على منصة Render</p>
        </div>
        <span class="pill">
            <span class="dot"></span>
            {{ 'Docker Container Active' if info.is_docker else 'Container Runtime Active' }}
        </span>
    </header>

    <section class="grid-stats">
        <div class="stat-card">
            <div class="stat-label">معرّف الحاوية (Container Hostname)</div>
            <div class="stat-val cyan">{{ info.hostname }}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">بيئة التشغيل (Runtime)</div>
            <div class="stat-val green">Python {{ info.python_version }} / Flask</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">المنفذ والخدمة (Port &amp; Service)</div>
            <div class="stat-val purple">{{ info.service_name }} :{{ info.port }}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">مدة تشغيل الحاوية (Uptime)</div>
            <div class="stat-val">{{ info.uptime }}</div>
        </div>
    </section>

    <main class="layout">
        <aside class="panel">
            <h2>إضافة سجل اختبار للحاوية</h2>
            <form method="post" action="{{ url_for('add_log') }}">
                <div class="field">
                    <label for="title">عنوان الاختبار *</label>
                    <input type="text" id="title" name="title" placeholder="مثال: اختبار نشر حاوية Docker على Render" required>
                </div>
                <div class="field">
                    <label for="author">الاسم / كود الاختبار المميز *</label>
                    <input type="text" id="author" name="author" placeholder="مثال: غزل - GZ2026" required>
                </div>
                <div class="field">
                    <label for="tag">التصنيف</label>
                    <select id="tag" name="tag">
                        <option value="Docker">Docker</option>
                        <option value="Render Cloud">Render Cloud</option>
                        <option value="API Health">API Health</option>
                    </select>
                </div>
                <button type="submit" class="btn btn-primary">إرسال وحفظ في الحاوية</button>
            </form>
        </aside>

        <div>
            <section class="panel">
                <h2>
                    <span>سجلات الاختبار النشطة داخل الحاوية</span>
                    <span class="badge">{{ logs|length }} سجل</span>
                </h2>
                <div class="log-list">
                    {% for item in logs %}
                    <article class="log-item">
                        <div class="log-head">
                            <span class="log-title">{{ item.title }}</span>
                            <span class="badge">{{ item.tag }}</span>
                        </div>
                        <div class="log-meta">
                            <span class="badge amber">الكود: {{ item.author }}</span>
                            <span>رقم #{{ item.id }}</span>
                            <span dir="ltr">{{ item.created_at }}</span>
                        </div>
                    </article>
                    {% endfor %}
                </div>
            </section>

            <section class="panel">
                <h2>فحص نقاط النهاية (Live Container API)</h2>
                <div class="api-actions">
                    <button type="button" class="btn btn-outline" onclick="checkEndpoint('/api/health')">فحص /api/health</button>
                    <button type="button" class="btn btn-outline" onclick="checkEndpoint('/api/status')">فحص /api/status</button>
                    <a class="btn btn-outline" href="/api/status" target="_blank">فتح JSON في تبويب جديد</a>
                </div>
                <pre id="api-output" class="api-box">اضغط على أحد أزرار الفحص لعرض استجابة JSON المباشرة من خادم Docker...</pre>
            </section>
        </div>
    </main>

    <footer>
        Gazal Docker Cloud — Hosted on Render via Dockerfile ({{ info.os_info }} | {{ info.server_time_utc }})
    </footer>
</div>

<script>
async function checkEndpoint(path) {
    const out = document.getElementById('api-output');
    out.textContent = 'جاري الاتصال بنقطة النهاية ' + path + ' ...';
    try {
        const res = await fetch(path);
        const data = await res.json();
        out.textContent = JSON.stringify(data, null, 2);
    } catch (err) {
        out.textContent = 'Error: ' + err.message;
    }
}
</script>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def index():
    return render_template_string(
        HTML_TEMPLATE,
        info=get_runtime_info(),
        logs=list(reversed(CONTAINER_LOGS)),
    )


@app.route("/add", methods=["POST"])
def add_log():
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    tag = request.form.get("tag", "Docker").strip() or "Docker"
    if title and author:
        next_id = (CONTAINER_LOGS[-1]["id"] + 1) if CONTAINER_LOGS else 1
        CONTAINER_LOGS.append(
            {
                "id": next_id,
                "title": title,
                "author": author,
                "tag": tag,
                "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            }
        )
    return redirect(url_for("index"))


@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify(
        {
            "status": "ok",
            "service": os.environ.get("RENDER_SERVICE_NAME", "gazal-docker-app"),
            "docker_env": os.path.exists("/.dockerenv"),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify(
        {
            "runtime": get_runtime_info(),
            "logs_count": len(CONTAINER_LOGS),
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port, debug=False)
