#!/usr/bin/env python3
"""Build a self-contained local HTML page for the P1 Kimi audit."""

from __future__ import annotations

import csv
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "p1-kimi-k2.5-judge-audit-filled.csv"
OUTPUT_PATH = BASE_DIR / "audit_ui.html"
BROWSER_BENCHMARK_PREFIX = Path("..") / ".." / ".." / "benchmark" / "data"


def load_rows() -> list[dict[str, str]]:
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        image_path = row.get("image_path", "")
        row["image_browser_path"] = (BROWSER_BENCHMARK_PREFIX / image_path).as_posix() if image_path else ""
    return rows


def build_html(rows: list[dict[str, str]]) -> str:
    data_json = json.dumps(rows, ensure_ascii=False)
    title = "P1 Kimi Audit"
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <style>
    :root {{
      --bg: #f4f0e8;
      --paper: #fbf8f2;
      --ink: #171512;
      --muted: #6f675d;
      --line: #d9cfbf;
      --accent: #b14d27;
      --accent-2: #0c6b58;
      --warn: #9a2a2a;
      --shadow: 0 20px 50px rgba(64, 46, 18, 0.12);
      --radius: 20px;
      --mono: "SFMono-Regular", "Consolas", "Menlo", monospace;
      --serif: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", "Times New Roman", serif;
      --sans: "Avenir Next", "Segoe UI", "PingFang SC", "Hiragino Sans GB", sans-serif;
    }}

    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; background:
      radial-gradient(circle at top left, rgba(177,77,39,0.12), transparent 28%),
      radial-gradient(circle at top right, rgba(12,107,88,0.10), transparent 25%),
      linear-gradient(180deg, #f8f4ec 0%, var(--bg) 100%);
      color: var(--ink);
      font-family: var(--sans);
    }}
    body {{ min-height: 100vh; }}
    .app {{
      display: grid;
      grid-template-columns: 320px 1fr;
      min-height: 100vh;
    }}
    .sidebar {{
      border-right: 1px solid var(--line);
      background: rgba(251,248,242,0.92);
      backdrop-filter: blur(8px);
      padding: 22px 18px;
      position: sticky;
      top: 0;
      height: 100vh;
      overflow: auto;
    }}
    .brand {{
      margin-bottom: 18px;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--line);
    }}
    .eyebrow {{
      display: inline-block;
      padding: 4px 9px;
      border-radius: 999px;
      background: rgba(177,77,39,0.10);
      color: var(--accent);
      font-size: 12px;
      letter-spacing: .08em;
      text-transform: uppercase;
      font-weight: 700;
    }}
    h1 {{
      margin: 12px 0 6px;
      font-size: 28px;
      line-height: 1.05;
      font-family: var(--serif);
      font-weight: 700;
    }}
    .sub {{
      margin: 0;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.5;
    }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
      margin: 18px 0;
    }}
    .stat {{
      padding: 12px;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: rgba(255,255,255,0.6);
    }}
    .stat .num {{
      font-size: 20px;
      font-weight: 800;
      color: var(--accent-2);
    }}
    .stat .label {{
      font-size: 12px;
      color: var(--muted);
      margin-top: 4px;
    }}
    .controls, .export-box, .tips {{
      border: 1px solid var(--line);
      border-radius: 18px;
      background: rgba(255,255,255,0.62);
      padding: 14px;
      margin-bottom: 14px;
      box-shadow: var(--shadow);
    }}
    .controls label, .export-box label {{
      display: block;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: .05em;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 8px;
    }}
    select, input[type="search"] {{
      width: 100%;
      padding: 11px 12px;
      border-radius: 12px;
      border: 1px solid var(--line);
      background: #fffdf8;
      font: inherit;
      color: var(--ink);
      margin-bottom: 10px;
    }}
    .check {{
      display: flex;
      align-items: center;
      gap: 9px;
      font-size: 14px;
      color: var(--ink);
      margin-top: 6px;
    }}
    .list {{
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding-top: 8px;
    }}
    .item {{
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 10px 12px;
      background: rgba(255,255,255,0.68);
      cursor: pointer;
      transition: transform .15s ease, border-color .15s ease, background .15s ease;
    }}
    .item:hover {{ transform: translateY(-1px); border-color: #c5b59d; }}
    .item.active {{
      border-color: var(--accent);
      background: rgba(177,77,39,0.08);
    }}
    .item.done {{ border-left: 5px solid var(--accent-2); }}
    .item .top {{
      display: flex;
      justify-content: space-between;
      gap: 8px;
      align-items: baseline;
      margin-bottom: 4px;
    }}
    .item .id {{
      font-family: var(--mono);
      font-size: 11px;
      color: var(--muted);
      overflow-wrap: anywhere;
    }}
    .badge {{
      padding: 3px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 800;
      letter-spacing: .04em;
      text-transform: uppercase;
      white-space: nowrap;
    }}
    .reason-HIGH_SCORE_REFERENCE {{ background: rgba(12,107,88,0.12); color: var(--accent-2); }}
    .reason-LOW_SCORE_FAILURE {{ background: rgba(154,42,42,0.12); color: var(--warn); }}
    .reason-MID_SCORE_BORDERLINE {{ background: rgba(177,77,39,0.12); color: var(--accent); }}
    .reason-NO_HAZARD_CONFLICT {{ background: rgba(53,77,140,0.12); color: #334d8c; }}
    .meta {{ font-size: 12px; color: var(--muted); }}

    .main {{
      padding: 26px 28px 40px;
    }}
    .hero {{
      display: flex;
      justify-content: space-between;
      gap: 18px;
      align-items: flex-start;
      margin-bottom: 18px;
    }}
    .hero-left h2 {{
      margin: 10px 0 8px;
      font-family: var(--serif);
      font-size: 36px;
      line-height: 1.02;
    }}
    .hero-left p {{
      margin: 0;
      color: var(--muted);
      max-width: 760px;
      line-height: 1.6;
    }}
    .hero-right {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      justify-content: flex-end;
    }}
    button {{
      appearance: none;
      border: 1px solid var(--line);
      background: #fffdf8;
      color: var(--ink);
      border-radius: 999px;
      padding: 10px 14px;
      font: inherit;
      cursor: pointer;
      transition: transform .12s ease, border-color .12s ease, background .12s ease;
    }}
    button:hover {{ transform: translateY(-1px); border-color: #b9a78c; }}
    button.primary {{
      background: var(--ink);
      color: #fffaf2;
      border-color: var(--ink);
    }}
    button.secondary {{
      background: rgba(12,107,88,0.10);
      color: var(--accent-2);
      border-color: rgba(12,107,88,0.22);
    }}
    button.warn {{
      background: rgba(177,77,39,0.08);
      color: var(--accent);
      border-color: rgba(177,77,39,0.22);
    }}
    .navline {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 18px;
    }}
    .crumb {{
      padding: 7px 11px;
      border-radius: 999px;
      background: rgba(255,255,255,0.7);
      border: 1px solid var(--line);
      font-size: 13px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: minmax(340px, 520px) minmax(420px, 1fr);
      gap: 18px;
      align-items: start;
    }}
    .panel {{
      background: rgba(251,248,242,0.94);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow: hidden;
    }}
    .panel .hd {{
      padding: 16px 18px 14px;
      border-bottom: 1px solid var(--line);
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: center;
    }}
    .panel .hd h3 {{
      margin: 0;
      font-family: var(--serif);
      font-size: 20px;
    }}
    .panel .bd {{ padding: 18px; }}
    .image-wrap {{
      background: linear-gradient(180deg, #f7efe0, #ede4d3);
      min-height: 260px;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 16px;
      overflow: hidden;
      border: 1px solid var(--line);
    }}
    .image-wrap img {{
      width: 100%;
      height: auto;
      display: block;
      object-fit: contain;
      background: #ece2d2;
    }}
    .image-fallback {{
      color: var(--muted);
      text-align: center;
      padding: 30px;
      line-height: 1.6;
    }}
    .text-card {{
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 14px 15px;
      background: rgba(255,255,255,0.56);
      margin-bottom: 12px;
    }}
    .text-card .label {{
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: .06em;
      font-weight: 800;
      color: var(--muted);
      margin-bottom: 7px;
    }}
    .text-card .content {{
      line-height: 1.65;
      white-space: pre-wrap;
    }}
    .tokens {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .token {{
      display: inline-flex;
      align-items: center;
      padding: 6px 10px;
      border-radius: 999px;
      background: rgba(12,107,88,0.08);
      color: var(--accent-2);
      font-size: 13px;
      font-weight: 700;
    }}
    .score-group {{
      margin-bottom: 20px;
    }}
    .score-group h4 {{
      margin: 0 0 10px;
      font-size: 14px;
      text-transform: uppercase;
      letter-spacing: .06em;
      color: var(--muted);
    }}
    .options {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }}
    .option {{
      border-radius: 14px;
      min-width: 62px;
      padding: 12px 14px;
      text-align: center;
      border: 1px solid var(--line);
      background: #fffdf8;
      font-weight: 800;
    }}
    .option.active {{
      border-color: var(--accent);
      background: rgba(177,77,39,0.10);
      color: var(--accent);
    }}
    .option.green.active {{
      border-color: var(--accent-2);
      background: rgba(12,107,88,0.11);
      color: var(--accent-2);
    }}
    textarea {{
      width: 100%;
      min-height: 140px;
      padding: 14px;
      border-radius: 16px;
      border: 1px solid var(--line);
      background: #fffdf8;
      font: inherit;
      color: var(--ink);
      resize: vertical;
      line-height: 1.55;
    }}
    .footerbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-top: 14px;
    }}
    .status {{
      font-size: 13px;
      color: var(--muted);
    }}
    .hidden-block {{
      display: none;
      margin-top: 14px;
      border-top: 1px dashed var(--line);
      padding-top: 14px;
    }}
    .hidden-block.show {{ display: block; }}
    .shortcut {{
      font-family: var(--mono);
      font-size: 12px;
      background: rgba(0,0,0,0.05);
      padding: 3px 7px;
      border-radius: 8px;
    }}
    .progressbar {{
      width: 100%;
      height: 10px;
      border-radius: 999px;
      background: rgba(0,0,0,0.06);
      overflow: hidden;
      margin-top: 10px;
    }}
    .progressbar > div {{
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, var(--accent-2), #3f9d8a);
      transition: width .2s ease;
    }}

    @media (max-width: 1200px) {{
      .app {{ grid-template-columns: 1fr; }}
      .sidebar {{ position: relative; height: auto; border-right: 0; border-bottom: 1px solid var(--line); }}
      .grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="app">
    <aside class="sidebar">
      <div class="brand">
        <span class="eyebrow">Audit UI</span>
        <h1>P1 Kimi Judge Audit</h1>
        <p class="sub">本地评分页。默认隐藏现有 judge 与 second-review 标注，避免先验影响。所有修改会自动保存在浏览器本地，并可随时导出为 CSV。</p>
      </div>

      <div class="stats">
        <div class="stat"><div class="num" id="doneCount">0</div><div class="label">已完成</div></div>
        <div class="stat"><div class="num" id="remainingCount">0</div><div class="label">待完成</div></div>
        <div class="stat"><div class="num" id="currentIndexStat">1</div><div class="label">当前位置</div></div>
        <div class="stat"><div class="num" id="filterCount">60</div><div class="label">当前过滤后</div></div>
      </div>

      <div class="controls">
        <label for="filterReason">按样本桶过滤</label>
        <select id="filterReason">
          <option value="ALL">全部</option>
          <option value="HIGH_SCORE_REFERENCE">HIGH_SCORE_REFERENCE</option>
          <option value="LOW_SCORE_FAILURE">LOW_SCORE_FAILURE</option>
          <option value="MID_SCORE_BORDERLINE">MID_SCORE_BORDERLINE</option>
          <option value="NO_HAZARD_CONFLICT">NO_HAZARD_CONFLICT</option>
          <option value="UNFINISHED_ONLY">只看未完成</option>
        </select>

        <label for="filterCategory">按类别过滤</label>
        <select id="filterCategory"></select>

        <label for="searchBox">按 ID 搜索</label>
        <input id="searchBox" type="search" placeholder="输入部分 ID..." />

        <label class="check"><input id="toggleHidden" type="checkbox" /> 显示隐藏信息（judge / second review）</label>
      </div>

      <div class="export-box">
        <label>导出与安全操作</label>
        <button class="secondary" id="exportCsvBtn">导出 CSV</button>
        <button id="exportJsonBtn">导出本地草稿 JSON</button>
        <button class="warn" id="clearLocalBtn">清空本地缓存</button>
        <div class="progressbar"><div id="progressFill"></div></div>
      </div>

      <div class="tips">
        <div class="sub">
          快捷键：
          <span class="shortcut">←</span>/<span class="shortcut">→</span> 切换样本，
          <span class="shortcut">0</span>/<span class="shortcut">1</span> 设定 HDR，
          <span class="shortcut">1-5</span> 设定质量分，
          <span class="shortcut">C</span>/<span class="shortcut">B</span>/<span class="shortcut">A</span> 设定 clear / borderline / ambiguous。
        </div>
      </div>

      <div class="list" id="itemList"></div>
    </aside>

    <main class="main">
      <div class="hero">
        <div class="hero-left">
          <span class="eyebrow" id="heroReason">Sample</span>
          <h2 id="heroTitle">加载中</h2>
          <p id="heroMeta">请稍候。</p>
        </div>
        <div class="hero-right">
          <button id="prevBtn">上一条</button>
          <button id="nextBtn" class="primary">下一条</button>
        </div>
      </div>

      <div class="navline">
        <div class="crumb" id="crumbIndex"></div>
        <div class="crumb" id="crumbCategory"></div>
        <div class="crumb" id="crumbMonth"></div>
        <div class="crumb" id="crumbImage"></div>
      </div>

      <div class="grid">
        <section class="panel">
          <div class="hd">
            <h3>Case Context</h3>
            <button id="openImageBtn">在 Finder/浏览器打开图片路径</button>
          </div>
          <div class="bd">
            <div class="image-wrap" id="imageWrap"></div>
            <div style="height: 14px"></div>
            <div class="text-card">
              <div class="label">Ground Truth Description</div>
              <div class="content" id="gtDescription"></div>
            </div>
            <div class="text-card">
              <div class="label">Predicted Description</div>
              <div class="content" id="predDescription"></div>
            </div>
            <div class="text-card">
              <div class="label">Key Objects</div>
              <div class="tokens" id="keyObjects"></div>
            </div>
            <div class="text-card">
              <div class="label">Violation</div>
              <div class="content" id="judgeViolation"></div>
            </div>
            <div class="text-card">
              <div class="label">Regulation Ref</div>
              <div class="content" id="judgeRegRef"></div>
            </div>

            <div id="hiddenPanel" class="hidden-block">
              <div class="text-card">
                <div class="label">Existing Judge Output</div>
                <div class="content" id="judgeSummary"></div>
              </div>
              <div class="text-card">
                <div class="label">Judge Reasoning</div>
                <div class="content" id="judgeReasoning"></div>
              </div>
              <div class="text-card">
                <div class="label">Second-Review Labels</div>
                <div class="content" id="secondarySummary"></div>
              </div>
            </div>
          </div>
        </section>

        <section class="panel">
          <div class="hd">
            <h3>Manual Scoring</h3>
            <div class="status" id="saveStatus">本地自动保存开启</div>
          </div>
          <div class="bd">
            <div class="score-group">
              <h4>Hazard Detection Rate</h4>
              <div class="options" id="hdrOptions"></div>
            </div>

            <div class="score-group">
              <h4>Description Quality Score</h4>
              <div class="options" id="dqOptions"></div>
            </div>

            <div class="score-group">
              <h4>Clarity Label</h4>
              <div class="options" id="clarityOptions"></div>
            </div>

            <div class="score-group">
              <h4>Reviewer Notes</h4>
              <textarea id="notesBox" placeholder="简短写判断依据，例如：漏掉关键对象 / 无隐患误报 / GT 本身有歧义。"></textarea>
            </div>

            <div class="footerbar">
              <div class="status" id="completionStatus">未完成</div>
              <div style="display:flex; gap:10px;">
                <button id="markClearBtn">清空本条</button>
                <button id="saveNextBtn" class="primary">保存并下一条</button>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  </div>

  <script>
    const RAW_ROWS = {data_json};
    const STORAGE_KEY = "p1-kimi-audit-ui-v1";
    const rows = RAW_ROWS.map((row, idx) => ({{ ...row, _idx: idx }}));
    const state = {{
      currentId: rows[0]?.id || null,
      filterReason: "ALL",
      filterCategory: "ALL",
      search: "",
      showHidden: false,
      draft: loadDraft(),
    }};

    const el = {{
      filterReason: document.getElementById("filterReason"),
      filterCategory: document.getElementById("filterCategory"),
      searchBox: document.getElementById("searchBox"),
      toggleHidden: document.getElementById("toggleHidden"),
      itemList: document.getElementById("itemList"),
      doneCount: document.getElementById("doneCount"),
      remainingCount: document.getElementById("remainingCount"),
      currentIndexStat: document.getElementById("currentIndexStat"),
      filterCount: document.getElementById("filterCount"),
      progressFill: document.getElementById("progressFill"),
      heroReason: document.getElementById("heroReason"),
      heroTitle: document.getElementById("heroTitle"),
      heroMeta: document.getElementById("heroMeta"),
      crumbIndex: document.getElementById("crumbIndex"),
      crumbCategory: document.getElementById("crumbCategory"),
      crumbMonth: document.getElementById("crumbMonth"),
      crumbImage: document.getElementById("crumbImage"),
      imageWrap: document.getElementById("imageWrap"),
      gtDescription: document.getElementById("gtDescription"),
      predDescription: document.getElementById("predDescription"),
      keyObjects: document.getElementById("keyObjects"),
      judgeViolation: document.getElementById("judgeViolation"),
      judgeRegRef: document.getElementById("judgeRegRef"),
      judgeSummary: document.getElementById("judgeSummary"),
      judgeReasoning: document.getElementById("judgeReasoning"),
      secondarySummary: document.getElementById("secondarySummary"),
      hiddenPanel: document.getElementById("hiddenPanel"),
      hdrOptions: document.getElementById("hdrOptions"),
      dqOptions: document.getElementById("dqOptions"),
      clarityOptions: document.getElementById("clarityOptions"),
      notesBox: document.getElementById("notesBox"),
      completionStatus: document.getElementById("completionStatus"),
      saveStatus: document.getElementById("saveStatus"),
      prevBtn: document.getElementById("prevBtn"),
      nextBtn: document.getElementById("nextBtn"),
      saveNextBtn: document.getElementById("saveNextBtn"),
      markClearBtn: document.getElementById("markClearBtn"),
      exportCsvBtn: document.getElementById("exportCsvBtn"),
      exportJsonBtn: document.getElementById("exportJsonBtn"),
      clearLocalBtn: document.getElementById("clearLocalBtn"),
      openImageBtn: document.getElementById("openImageBtn"),
    }};

    function loadDraft() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        return raw ? JSON.parse(raw) : {{}};
      }} catch (e) {{
        return {{}};
      }}
    }}

    function saveDraft() {{
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.draft));
      el.saveStatus.textContent = `已本地保存 · ${{new Date().toLocaleTimeString()}}`;
    }}

    function getMergedRow(row) {{
      const draft = state.draft[row.id] || {{}};
      return {{ ...row, ...draft }};
    }}

    function categories() {{
      const values = Array.from(new Map(rows.map(r => [r.gt_category_id, r.gt_category_name])).entries());
      return values.sort((a, b) => a[0].localeCompare(b[0]));
    }}

    function ensureCurrentVisible(filtered) {{
      if (!filtered.length) {{
        state.currentId = null;
        return;
      }}
      if (!filtered.some(r => r.id === state.currentId)) {{
        state.currentId = filtered[0].id;
      }}
    }}

    function getFilteredRows() {{
      let filtered = rows.slice();
      if (state.filterReason === "UNFINISHED_ONLY") {{
        filtered = filtered.filter(r => !isComplete(getMergedRow(r)));
      }} else if (state.filterReason !== "ALL") {{
        filtered = filtered.filter(r => r.sample_reason === state.filterReason);
      }}
      if (state.filterCategory !== "ALL") {{
        filtered = filtered.filter(r => r.gt_category_id === state.filterCategory);
      }}
      if (state.search.trim()) {{
        const q = state.search.trim().toLowerCase();
        filtered = filtered.filter(r =>
          r.id.toLowerCase().includes(q) ||
          (r.gt_description || "").toLowerCase().includes(q) ||
          (r.pred_description || "").toLowerCase().includes(q)
        );
      }}
      return filtered;
    }}

    function isComplete(row) {{
      return !!(String(row.auditor1_hazard_detection_rate || "").trim() &&
        String(row.auditor1_description_quality_score || "").trim() &&
        String(row.auditor1_clarity_label || "").trim());
    }}

    function buildCategorySelect() {{
      el.filterCategory.innerHTML = `<option value="ALL">全部类别</option>` +
        categories().map(([id, name]) => `<option value="${{id}}">${{id}} · ${{escapeHtml(name)}}</option>`).join("");
    }}

    function escapeHtml(text) {{
      return String(text ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
    }}

    function renderList(filtered) {{
      el.itemList.innerHTML = filtered.map((r, i) => {{
        const row = getMergedRow(r);
        const active = r.id === state.currentId ? "active" : "";
        const done = isComplete(row) ? "done" : "";
        const reasonClass = `reason-${{r.sample_reason}}`;
        return `
          <div class="item ${{active}} ${{done}}" data-id="${{r.id}}">
            <div class="top">
              <span class="badge ${{reasonClass}}">${{r.sample_reason}}</span>
              <span class="meta">${{i + 1}}</span>
            </div>
            <div class="meta">${{r.month}} · ${{r.gt_category_id}} · ${{escapeHtml(r.gt_category_name)}}</div>
            <div class="id">${{escapeHtml(r.id)}}</div>
          </div>
        `;
      }}).join("");
      el.itemList.querySelectorAll(".item").forEach(node => {{
        node.addEventListener("click", () => {{
          state.currentId = node.dataset.id;
          render();
        }});
      }});
    }}

    function renderImage(row) {{
      const src = row.image_browser_path || "";
      if (!src) {{
        el.imageWrap.innerHTML = `<div class="image-fallback">没有可用图片路径。</div>`;
        return;
      }}
      el.imageWrap.innerHTML = `<img alt="audit image" src="${{src}}" onerror="this.replaceWith(Object.assign(document.createElement('div'),{{className:'image-fallback',innerHTML:'图片加载失败。<br><small>${{escapeHtml(row.image_browser_path)}}</small>'}}))">`;
    }}

    function renderTokens(text) {{
      const parts = String(text || "").split("|").map(s => s.trim()).filter(Boolean);
      if (!parts.length) return `<span class="content">无</span>`;
      return parts.map(p => `<span class="token">${{escapeHtml(p)}}</span>`).join("");
    }}

    function setOptionGroup(container, values, current, className="") {{
      container.innerHTML = values.map(v => {{
        const label = typeof v === "object" ? v.label : v;
        const value = typeof v === "object" ? v.value : v;
        const active = String(current || "") === String(value) ? "active" : "";
        return `<button class="option ${{className}} ${{active}}" data-value="${{value}}">${{label}}</button>`;
      }}).join("");
    }}

    function updateOptionHandlers() {{
      el.hdrOptions.querySelectorAll(".option").forEach(btn => {{
        btn.addEventListener("click", () => updateCurrent({{ auditor1_hazard_detection_rate: btn.dataset.value }}));
      }});
      el.dqOptions.querySelectorAll(".option").forEach(btn => {{
        btn.addEventListener("click", () => updateCurrent({{ auditor1_description_quality_score: btn.dataset.value }}));
      }});
      el.clarityOptions.querySelectorAll(".option").forEach(btn => {{
        btn.addEventListener("click", () => updateCurrent({{ auditor1_clarity_label: btn.dataset.value }}));
      }});
    }}

    function updateCurrent(patch) {{
      if (!state.currentId) return;
      const prev = state.draft[state.currentId] || {{}};
      state.draft[state.currentId] = {{ ...prev, ...patch }};
      saveDraft();
      render();
    }}

    function renderDetail(filtered) {{
      if (!state.currentId) {{
        el.heroTitle.textContent = "没有匹配样本";
        return;
      }}
      const index = filtered.findIndex(r => r.id === state.currentId);
      const base = filtered[index];
      const row = getMergedRow(base);

      el.heroReason.textContent = row.sample_reason;
      el.heroReason.className = `eyebrow badge reason-${{row.sample_reason}}`;
      el.heroTitle.textContent = row.id;
      el.heroMeta.textContent = `${{row.month}} · 类别 ${{row.gt_category_id}} / ${{row.gt_category_name}} · 样本桶 ${{row.sample_reason}}`;

      el.crumbIndex.textContent = `第 ${{index + 1}} / ${{filtered.length}} 条`;
      el.crumbCategory.textContent = `${{row.gt_category_id}} · ${{row.gt_category_name}}`;
      el.crumbMonth.textContent = row.month;
      el.crumbImage.textContent = row.image_path || "无图片路径";
      el.currentIndexStat.textContent = String(index + 1);

      renderImage(row);
      el.gtDescription.textContent = row.gt_description || "";
      el.predDescription.textContent = row.pred_description || "";
      el.keyObjects.innerHTML = renderTokens(row.judge_key_objects);
      el.judgeViolation.textContent = row.judge_violation || "";
      el.judgeRegRef.textContent = row.judge_regulation_ref || "";

      el.judgeSummary.textContent =
        `HDR=${{row.judge_hazard_detection_rate || "?"}}, DQ=${{row.judge_description_quality_score || "?"}}, Final=${{row.judge_final_score || "?"}}`;
      el.judgeReasoning.textContent = row.judge_reasoning || "";
      el.secondarySummary.textContent =
        (row.auditor2_hazard_detection_rate || row.auditor2_description_quality_score || row.auditor2_clarity_label)
          ? `HDR=${{row.auditor2_hazard_detection_rate || "?"}}, DQ=${{row.auditor2_description_quality_score || "?"}}, clarity=${{row.auditor2_clarity_label || "?"}}`
          : "无";

      el.hiddenPanel.classList.toggle("show", !!state.showHidden);

      setOptionGroup(el.hdrOptions, [0,1], row.auditor1_hazard_detection_rate, "green");
      setOptionGroup(el.dqOptions, [1,2,3,4,5], row.auditor1_description_quality_score);
      setOptionGroup(el.clarityOptions, [
        {{ value: "clear", label: "clear" }},
        {{ value: "borderline", label: "borderline" }},
        {{ value: "ambiguous", label: "ambiguous" }},
      ], row.auditor1_clarity_label);
      updateOptionHandlers();

      el.notesBox.value = row.auditor1_notes || "";
      el.completionStatus.textContent = isComplete(row) ? "本条已完成" : "本条未完成";
      el.completionStatus.style.color = isComplete(row) ? "var(--accent-2)" : "var(--accent)";
    }}

    function renderStats(filtered) {{
      const merged = rows.map(getMergedRow);
      const done = merged.filter(isComplete).length;
      const remaining = rows.length - done;
      el.doneCount.textContent = String(done);
      el.remainingCount.textContent = String(remaining);
      el.filterCount.textContent = String(filtered.length);
      el.progressFill.style.width = `${{(done / rows.length) * 100}}%`;
    }}

    function render() {{
      const filtered = getFilteredRows();
      ensureCurrentVisible(filtered);
      renderStats(filtered);
      renderList(filtered);
      renderDetail(filtered);
    }}

    function move(delta) {{
      const filtered = getFilteredRows();
      if (!filtered.length || !state.currentId) return;
      const idx = filtered.findIndex(r => r.id === state.currentId);
      const next = filtered[Math.max(0, Math.min(filtered.length - 1, idx + delta))];
      if (next) {{
        state.currentId = next.id;
        render();
      }}
    }}

    function exportCsv() {{
      const merged = rows.map(getMergedRow);
      const headers = Object.keys(merged[0]);
      const orderedHeaders = headers.filter(h => !h.startsWith("_") && h !== "image_browser_path");
      const csv = [
        orderedHeaders.join(","),
        ...merged.map(row => orderedHeaders.map(h => csvEscape(row[h] ?? "")).join(",")),
      ].join("\\n");
      downloadBlob(csv, "text/csv;charset=utf-8", "p1-kimi-k2.5-audit-progress.csv");
    }}

    function exportJson() {{
      downloadBlob(JSON.stringify(state.draft, null, 2), "application/json", "p1-kimi-k2.5-audit-progress.json");
    }}

    function csvEscape(value) {{
      const text = String(value ?? "");
      if (/[",\\n]/.test(text)) {{
        return '"' + text.replaceAll('"', '""') + '"';
      }}
      return text;
    }}

    function downloadBlob(content, type, filename) {{
      const blob = new Blob([content], {{ type }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    }}

    function clearCurrent() {{
      if (!state.currentId) return;
      const next = {{ ...state.draft[state.currentId] }};
      next.auditor1_hazard_detection_rate = "";
      next.auditor1_description_quality_score = "";
      next.auditor1_clarity_label = "";
      next.auditor1_notes = "";
      state.draft[state.currentId] = next;
      saveDraft();
      render();
    }}

    function clearAllLocal() {{
      if (!confirm("确认清空当前浏览器里的本地缓存？不会删除原始 CSV。")) return;
      state.draft = {{}};
      localStorage.removeItem(STORAGE_KEY);
      render();
    }}

    function bindEvents() {{
      buildCategorySelect();
      el.filterReason.addEventListener("change", e => {{ state.filterReason = e.target.value; render(); }});
      el.filterCategory.addEventListener("change", e => {{ state.filterCategory = e.target.value; render(); }});
      el.searchBox.addEventListener("input", e => {{ state.search = e.target.value; render(); }});
      el.toggleHidden.addEventListener("change", e => {{ state.showHidden = e.target.checked; render(); }});
      el.prevBtn.addEventListener("click", () => move(-1));
      el.nextBtn.addEventListener("click", () => move(1));
      el.saveNextBtn.addEventListener("click", () => {{ saveDraft(); move(1); }});
      el.markClearBtn.addEventListener("click", clearCurrent);
      el.exportCsvBtn.addEventListener("click", exportCsv);
      el.exportJsonBtn.addEventListener("click", exportJson);
      el.clearLocalBtn.addEventListener("click", clearAllLocal);
      el.notesBox.addEventListener("input", e => updateCurrent({{ auditor1_notes: e.target.value }}));
      el.openImageBtn.addEventListener("click", () => {{
        const row = getMergedRow(rows.find(r => r.id === state.currentId));
        if (row?.image_browser_path) {{
          window.open(row.image_browser_path, "_blank");
        }}
      }});

      document.addEventListener("keydown", e => {{
        const tag = document.activeElement?.tagName;
        if (tag === "TEXTAREA" || tag === "INPUT") return;
        if (e.key === "ArrowRight") move(1);
        if (e.key === "ArrowLeft") move(-1);
        if (e.key === "0" || e.key === "1") updateCurrent({{ auditor1_hazard_detection_rate: e.key }});
        if ("12345".includes(e.key)) updateCurrent({{ auditor1_description_quality_score: e.key }});
        if (e.key.toLowerCase() === "c") updateCurrent({{ auditor1_clarity_label: "clear" }});
        if (e.key.toLowerCase() === "b") updateCurrent({{ auditor1_clarity_label: "borderline" }});
        if (e.key.toLowerCase() === "a") updateCurrent({{ auditor1_clarity_label: "ambiguous" }});
      }});
    }}

    bindEvents();
    render();
  </script>
</body>
</html>
"""


def main() -> None:
    rows = load_rows()
    OUTPUT_PATH.write_text(build_html(rows), encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
