#!/usr/bin/env python3
"""Build a self-contained local HTML page for the P2 MCQ ambiguity audit."""

from __future__ import annotations

import csv
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "p2-gemini-mcq-ambiguity-audit.csv"
OUTPUT_PATH = BASE_DIR / "ambiguity_audit_ui.html"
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
    title = "P2 MCQ Ambiguity Audit"
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <style>
    :root {{
      --bg: #f3efe5;
      --paper: #fbf8f2;
      --ink: #181510;
      --muted: #71685b;
      --line: #d7cebf;
      --accent: #9e4d2b;
      --accent-2: #0f6658;
      --warn: #8b2f2f;
      --shadow: 0 20px 50px rgba(55, 41, 17, 0.12);
      --radius: 20px;
      --serif: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", "Times New Roman", serif;
      --sans: "Avenir Next", "Segoe UI", "PingFang SC", "Hiragino Sans GB", sans-serif;
      --mono: "SFMono-Regular", "Consolas", "Menlo", monospace;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background:
        radial-gradient(circle at top left, rgba(158,77,43,0.10), transparent 28%),
        radial-gradient(circle at top right, rgba(15,102,88,0.09), transparent 25%),
        linear-gradient(180deg, #f8f4ec 0%, var(--bg) 100%);
      color: var(--ink);
      font-family: var(--sans);
    }}
    .app {{ display: grid; grid-template-columns: 320px 1fr; min-height: 100vh; }}
    .sidebar {{
      position: sticky; top: 0; height: 100vh; overflow: auto;
      border-right: 1px solid var(--line);
      background: rgba(251,248,242,0.93);
      backdrop-filter: blur(8px);
      padding: 22px 18px;
    }}
    .brand {{ margin-bottom: 18px; padding-bottom: 18px; border-bottom: 1px solid var(--line); }}
    .eyebrow {{
      display: inline-block; padding: 4px 9px; border-radius: 999px;
      background: rgba(158,77,43,0.10); color: var(--accent);
      font-size: 12px; letter-spacing: .08em; text-transform: uppercase; font-weight: 700;
    }}
    h1 {{ margin: 12px 0 6px; font-size: 28px; line-height: 1.05; font-family: var(--serif); }}
    .sub {{ margin: 0; color: var(--muted); font-size: 14px; line-height: 1.55; }}
    .stats {{
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin: 18px 0;
    }}
    .stat {{
      padding: 12px; border: 1px solid var(--line); border-radius: 16px; background: rgba(255,255,255,0.60);
    }}
    .num {{ font-size: 20px; font-weight: 800; color: var(--accent-2); }}
    .label {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
    .controls, .export-box, .tips {{
      border: 1px solid var(--line); border-radius: 18px; background: rgba(255,255,255,0.62);
      padding: 14px; margin-bottom: 14px; box-shadow: var(--shadow);
    }}
    .controls label, .export-box label {{
      display: block; font-size: 12px; font-weight: 700; letter-spacing: .05em;
      text-transform: uppercase; color: var(--muted); margin-bottom: 8px;
    }}
    select, input[type="search"] {{
      width: 100%; padding: 11px 12px; border-radius: 12px; border: 1px solid var(--line);
      background: #fffdf8; font: inherit; color: var(--ink); margin-bottom: 10px;
    }}
    .check {{ display: flex; align-items: center; gap: 9px; font-size: 14px; color: var(--ink); }}
    .list {{ display: flex; flex-direction: column; gap: 8px; padding-top: 8px; }}
    .item {{
      border: 1px solid var(--line); border-radius: 14px; padding: 10px 12px;
      background: rgba(255,255,255,0.68); cursor: pointer;
    }}
    .item.active {{ border-color: var(--accent); background: rgba(158,77,43,0.08); }}
    .item.done {{ border-left: 5px solid var(--accent-2); }}
    .item .top {{ display: flex; justify-content: space-between; gap: 8px; align-items: baseline; margin-bottom: 4px; }}
    .item .id {{ font-family: var(--mono); font-size: 11px; color: var(--muted); overflow-wrap: anywhere; }}
    .badge {{
      padding: 3px 8px; border-radius: 999px; font-size: 11px; font-weight: 800;
      letter-spacing: .04em; text-transform: uppercase; white-space: nowrap;
    }}
    .reason-ALL4_WRONG {{ background: rgba(139,47,47,0.12); color: var(--warn); }}
    .reason-THREE_OF_FOUR_WRONG {{ background: rgba(158,77,43,0.12); color: var(--accent); }}
    .reason-LOWER_CONSENSUS_COVERAGE {{ background: rgba(15,102,88,0.12); color: var(--accent-2); }}
    .meta {{ font-size: 12px; color: var(--muted); }}
    .main {{ padding: 26px 28px 40px; }}
    .hero {{ display: flex; justify-content: space-between; gap: 18px; align-items: flex-start; margin-bottom: 18px; }}
    .hero h2 {{ margin: 10px 0 8px; font-family: var(--serif); font-size: 36px; line-height: 1.02; }}
    .hero p {{ margin: 0; color: var(--muted); max-width: 760px; line-height: 1.6; }}
    button {{
      appearance: none; border: 1px solid var(--line); background: #fffdf8; color: var(--ink);
      border-radius: 999px; padding: 10px 14px; font: inherit; cursor: pointer;
    }}
    button.primary {{ background: var(--ink); color: #fffaf2; border-color: var(--ink); }}
    button.secondary {{ background: rgba(15,102,88,0.10); color: var(--accent-2); border-color: rgba(15,102,88,0.22); }}
    button.warn {{ background: rgba(158,77,43,0.08); color: var(--accent); border-color: rgba(158,77,43,0.22); }}
    .grid {{ display: grid; grid-template-columns: minmax(340px, 520px) minmax(420px, 1fr); gap: 18px; align-items: start; }}
    .panel {{ background: rgba(251,248,242,0.94); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); overflow: hidden; }}
    .panel .hd {{ padding: 16px 18px 14px; border-bottom: 1px solid var(--line); display: flex; justify-content: space-between; gap: 12px; align-items: center; }}
    .panel .hd h3 {{ margin: 0; font-family: var(--serif); font-size: 20px; }}
    .panel .bd {{ padding: 18px; }}
    .image-wrap {{
      background: linear-gradient(180deg, #f7efe0, #ede4d3); min-height: 260px;
      display: flex; align-items: center; justify-content: center;
      border-radius: 16px; overflow: hidden; border: 1px solid var(--line);
    }}
    .image-wrap img {{ width: 100%; height: auto; display: block; object-fit: contain; background: #ece2d2; }}
    .image-fallback {{ color: var(--muted); text-align: center; padding: 30px; line-height: 1.6; }}
    .text-card {{
      border: 1px solid var(--line); border-radius: 16px; padding: 14px 15px;
      background: rgba(255,255,255,0.56); margin-bottom: 12px;
    }}
    .text-card .label {{
      font-size: 12px; text-transform: uppercase; letter-spacing: .06em;
      font-weight: 800; color: var(--muted); margin-bottom: 7px;
    }}
    .text-card .content {{ line-height: 1.65; white-space: pre-wrap; }}
    .option-list {{ display: grid; gap: 10px; }}
    .mcq {{
      border: 1px solid var(--line); border-radius: 16px; padding: 12px 14px; background: #fffdf8;
    }}
    .mcq.gold {{ border-color: rgba(15,102,88,0.28); background: rgba(15,102,88,0.07); }}
    .mcq .key {{ font-family: var(--mono); font-weight: 800; color: var(--accent); margin-right: 8px; }}
    .score-group {{ margin-bottom: 20px; }}
    .score-group h4 {{ margin: 0 0 10px; font-size: 14px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }}
    .options {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .option {{
      border-radius: 14px; min-width: 74px; padding: 12px 14px; text-align: center;
      border: 1px solid var(--line); background: #fffdf8; font-weight: 800;
    }}
    .option.active {{ border-color: var(--accent); background: rgba(158,77,43,0.10); color: var(--accent); }}
    .option.green.active {{ border-color: var(--accent-2); background: rgba(15,102,88,0.11); color: var(--accent-2); }}
    textarea {{
      width: 100%; min-height: 130px; padding: 14px; border-radius: 16px; border: 1px solid var(--line);
      background: #fffdf8; font: inherit; color: var(--ink); resize: vertical; line-height: 1.55;
    }}
    .footerbar {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-top: 14px; }}
    .status {{ font-size: 13px; color: var(--muted); }}
    .hidden-block {{ display: none; margin-top: 14px; border-top: 1px dashed var(--line); padding-top: 14px; }}
    .hidden-block.show {{ display: block; }}
    .shortcut {{ font-family: var(--mono); font-size: 12px; background: rgba(0,0,0,0.05); padding: 3px 7px; border-radius: 8px; }}
    .progressbar {{ width: 100%; height: 10px; border-radius: 999px; background: rgba(0,0,0,0.06); overflow: hidden; margin-top: 10px; }}
    .progressbar > div {{ height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent-2), #3f9d8a); }}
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
        <h1>P2 MCQ Ambiguity Audit</h1>
        <p class="sub">本地标注页。它聚焦 strongest-model hard MCQ cases，用来判断 benchmark 难例到底是清晰、边界，还是本身有歧义。</p>
      </div>

      <div class="stats">
        <div class="stat"><div class="num" id="doneCount">0</div><div class="label">已完成</div></div>
        <div class="stat"><div class="num" id="remainingCount">0</div><div class="label">待完成</div></div>
        <div class="stat"><div class="num" id="currentIndexStat">1</div><div class="label">当前位置</div></div>
        <div class="stat"><div class="num" id="filterCount">60</div><div class="label">当前过滤后</div></div>
      </div>

      <div class="controls">
        <label for="filterReason">按难度桶过滤</label>
        <select id="filterReason">
          <option value="ALL">全部</option>
          <option value="ALL4_WRONG">ALL4_WRONG</option>
          <option value="THREE_OF_FOUR_WRONG">THREE_OF_FOUR_WRONG</option>
          <option value="LOWER_CONSENSUS_COVERAGE">LOWER_CONSENSUS_COVERAGE</option>
          <option value="UNFINISHED_ONLY">只看未完成</option>
        </select>

        <label for="filterCategory">按类别过滤</label>
        <select id="filterCategory"></select>

        <label for="filterMonth">按月份过滤</label>
        <select id="filterMonth"></select>

        <label for="searchBox">按 ID 搜索</label>
        <input id="searchBox" type="search" placeholder="输入部分 ID..." />

        <label class="check"><input id="toggleHidden" type="checkbox" /> 显示隐藏信息（GT 描述 / judge criteria / 模型预测）</label>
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
          <span class="shortcut">C</span>/<span class="shortcut">B</span>/<span class="shortcut">A</span> 设定 clear / borderline / ambiguous，
          <span class="shortcut">Y</span>/<span class="shortcut">N</span>/<span class="shortcut">U</span> 设定 gold should stand。
        </div>
      </div>

      <div class="list" id="itemList"></div>
    </aside>

    <main class="main">
      <div class="hero">
        <div>
          <span class="eyebrow">P2</span>
          <h2>Hard MCQ Ambiguity Audit</h2>
          <p>默认显示图片、问题、选项和 gold answer。隐藏区会展示 GT 描述、judge criteria 与多模型预测，仅在你需要额外上下文时再展开。</p>
        </div>
        <div>
          <button id="prevBtn">上一条</button>
          <button class="primary" id="nextBtn">下一条</button>
        </div>
      </div>

      <div class="grid">
        <section class="panel">
          <div class="hd"><h3>Case View</h3><span class="meta" id="caseMeta"></span></div>
          <div class="bd">
            <div class="image-wrap" id="imageWrap"></div>
            <div class="text-card">
              <div class="label">Question</div>
              <div class="content" id="questionText"></div>
            </div>
            <div class="text-card">
              <div class="label">Options</div>
              <div class="option-list" id="optionsList"></div>
            </div>
            <div class="text-card">
              <div class="label">Gold Answer</div>
              <div class="content" id="goldAnswerText"></div>
            </div>
            <div class="hidden-block" id="hiddenBlock">
              <div class="text-card">
                <div class="label">GT Description</div>
                <div class="content" id="gtDescriptionText"></div>
              </div>
              <div class="text-card">
                <div class="label">Judge Criteria</div>
                <div class="content" id="judgeCriteriaText"></div>
              </div>
              <div class="text-card">
                <div class="label">Model Predictions</div>
                <div class="content" id="modelPredsText"></div>
              </div>
            </div>
          </div>
        </section>

        <section class="panel">
          <div class="hd"><h3>Manual Scoring</h3><span class="meta" id="saveStatus">未保存</span></div>
          <div class="bd">
            <div class="score-group">
              <h4>Clarity Label</h4>
              <div class="options" id="clarityOptions"></div>
            </div>
            <div class="score-group">
              <h4>Gold Should Stand</h4>
              <div class="options" id="goldStandOptions"></div>
            </div>
            <div class="score-group">
              <h4>Your Selected Answer</h4>
              <div class="options" id="answerOptions"></div>
            </div>
            <div class="score-group">
              <h4>Notes</h4>
              <textarea id="notesBox" placeholder="简短写原因，例如：选项边界模糊；图像证据不足；gold 合理但 distractor 太强；或 clearly supports gold。"></textarea>
            </div>
            <div class="footerbar">
              <div class="status" id="completionText"></div>
              <button class="secondary" id="markDoneBtn">保存当前条目</button>
            </div>
          </div>
        </section>
      </div>
    </main>
  </div>

  <script>
    const RAW_ROWS = {data_json};
    const STORAGE_KEY = "p2_mcq_ambiguity_audit_ui_v1";
    const EXPORT_FILENAME = "p2-gemini-mcq-ambiguity-audit-progress.csv";

    const state = {{
      rows: RAW_ROWS.map((row, idx) => ({{ ...row, _idx: idx }})),
      currentId: RAW_ROWS.length ? RAW_ROWS[0].id : null,
      showHidden: false,
      filterReason: "ALL",
      filterCategory: "ALL",
      filterMonth: "ALL",
      search: "",
    }};

    function loadLocalDraft() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) return;
        const draft = JSON.parse(raw);
        const byId = new Map(state.rows.map(row => [row.id, row]));
        draft.forEach(saved => {{
          const row = byId.get(saved.id);
          if (row) Object.assign(row, saved);
        }});
      }} catch (err) {{
        console.error(err);
      }}
    }}

    function persistLocalDraft() {{
      const serializable = state.rows.map(row => {{
        const copy = {{ ...row }};
        delete copy.image_browser_path;
        delete copy._idx;
        return copy;
      }});
      localStorage.setItem(STORAGE_KEY, JSON.stringify(serializable));
      const now = new Date();
      document.getElementById("saveStatus").textContent = `已保存到浏览器本地 · ${{now.toLocaleTimeString()}}`;
    }}

    function isDone(row) {{
      return Boolean((row.auditor1_clarity_label || "").trim() && (row.auditor1_gold_should_stand || "").trim());
    }}

    function filteredRows() {{
      return state.rows.filter(row => {{
        if (state.filterReason === "UNFINISHED_ONLY" && isDone(row)) return false;
        if (state.filterReason !== "ALL" && state.filterReason !== "UNFINISHED_ONLY" && row.sample_reason !== state.filterReason) return false;
        if (state.filterCategory !== "ALL" && row.gt_category_id !== state.filterCategory) return false;
        if (state.filterMonth !== "ALL" && row.month !== state.filterMonth) return false;
        if (state.search && !row.id.toLowerCase().includes(state.search.toLowerCase())) return false;
        return true;
      }});
    }}

    function currentRow() {{
      const rows = filteredRows();
      const match = rows.find(row => row.id === state.currentId);
      return match || rows[0] || null;
    }}

    function updateCurrent(patch) {{
      const row = currentRow();
      if (!row) return;
      Object.assign(row, patch);
      persistLocalDraft();
      render();
    }}

    function go(delta) {{
      const rows = filteredRows();
      if (!rows.length) return;
      let index = rows.findIndex(row => row.id === state.currentId);
      if (index === -1) index = 0;
      index = Math.max(0, Math.min(rows.length - 1, index + delta));
      state.currentId = rows[index].id;
      render();
    }}

    function renderSidebar() {{
      const rows = filteredRows();
      const list = document.getElementById("itemList");
      list.innerHTML = "";
      rows.forEach(row => {{
        const item = document.createElement("div");
        item.className = "item" + (row.id === state.currentId ? " active" : "") + (isDone(row) ? " done" : "");
        item.innerHTML = `
          <div class="top">
            <span class="badge reason-${{row.sample_reason}}">${{row.sample_reason}}</span>
            <span class="meta">${{row.month}} · ${{row.num_models_wrong}}/4 wrong</span>
          </div>
          <div class="id">${{row.id}}</div>
          <div class="meta">${{row.gt_category_id}} · ${{row.gold_answer_name}}</div>
        `;
        item.onclick = () => {{
          state.currentId = row.id;
          render();
        }};
        list.appendChild(item);
      }});
    }}

    function renderFilters() {{
      const categorySel = document.getElementById("filterCategory");
      const monthSel = document.getElementById("filterMonth");
      if (!categorySel.dataset.ready) {{
        const categories = Array.from(new Set(state.rows.map(row => row.gt_category_id))).sort();
        categorySel.innerHTML = `<option value="ALL">全部</option>` + categories.map(cat => `<option value="${{cat}}">${{cat}}</option>`).join("");
        categorySel.dataset.ready = "1";
      }}
      if (!monthSel.dataset.ready) {{
        const months = Array.from(new Set(state.rows.map(row => row.month))).sort();
        monthSel.innerHTML = `<option value="ALL">全部</option>` + months.map(month => `<option value="${{month}}">${{month}}</option>`).join("");
        monthSel.dataset.ready = "1";
      }}
      categorySel.value = state.filterCategory;
      monthSel.value = state.filterMonth;
    }}

    function renderMain() {{
      const row = currentRow();
      const rows = filteredRows();
      document.getElementById("filterCount").textContent = String(rows.length);
      document.getElementById("doneCount").textContent = String(state.rows.filter(isDone).length);
      document.getElementById("remainingCount").textContent = String(state.rows.length - state.rows.filter(isDone).length);
      document.getElementById("currentIndexStat").textContent = row ? String(rows.findIndex(r => r.id === row.id) + 1) : "0";
      document.getElementById("progressFill").style.width = `${{(state.rows.filter(isDone).length / state.rows.length) * 100}}%`;
      document.getElementById("completionText").textContent = row ? `当前：${{row.id}}` : "无可用样本";

      if (!row) return;

      document.getElementById("caseMeta").textContent = `${{row.sample_reason}} · ${{row.month}} · category ${{row.gt_category_id}} · ${{row.num_models_wrong}}/4 wrong`;
      document.getElementById("questionText").textContent = row.question || "";
      document.getElementById("goldAnswerText").textContent = `${{row.gold_answer}} · ${{row.gold_answer_name}}`;
      document.getElementById("gtDescriptionText").textContent = row.gt_description || "";
      try {{
        document.getElementById("judgeCriteriaText").textContent = JSON.stringify(JSON.parse(row.judge_criteria_json || "{{}}"), null, 2);
      }} catch {{
        document.getElementById("judgeCriteriaText").textContent = row.judge_criteria_json || "";
      }}
      document.getElementById("modelPredsText").textContent = [
        `Gemini: ${{row.gemini_pred_answer}} · ${{row.gemini_pred_name}}`,
        `Kimi: ${{row.kimi_pred_answer}} · ${{row.kimi_pred_name}}`,
        `Claude: ${{row.claude_pred_answer}} · ${{row.claude_pred_name}}`,
        `Qwen-Plus: ${{row.qwen_plus_pred_answer}} · ${{row.qwen_plus_pred_name}}`,
      ].join("\\n");

      const optionsList = document.getElementById("optionsList");
      optionsList.innerHTML = ["A", "B", "C", "D"].map(key => `
        <div class="mcq ${{row.gold_answer === key ? "gold" : ""}}">
          <span class="key">${{key}}</span>${{row["option_" + key] || ""}}
        </div>
      `).join("");

      const imageWrap = document.getElementById("imageWrap");
      if (row.image_browser_path) {{
        imageWrap.innerHTML = `<img src="${{row.image_browser_path}}" alt="${{row.id}}" />`;
      }} else {{
        imageWrap.innerHTML = `<div class="image-fallback">No image found for this item.</div>`;
      }}

      const hiddenBlock = document.getElementById("hiddenBlock");
      hiddenBlock.className = "hidden-block" + (state.showHidden ? " show" : "");

      renderChoiceGroup("clarityOptions", row.auditor1_clarity_label, [
        ["clear", "clear"],
        ["borderline", "borderline"],
        ["ambiguous", "ambiguous"],
      ], value => updateCurrent({{ auditor1_clarity_label: value }}), true);

      renderChoiceGroup("goldStandOptions", row.auditor1_gold_should_stand, [
        ["yes", "yes"],
        ["no", "no"],
        ["uncertain", "uncertain"],
      ], value => updateCurrent({{ auditor1_gold_should_stand: value }}), true);

      renderChoiceGroup("answerOptions", row.auditor1_selected_answer, [
        ["A", "A"],
        ["B", "B"],
        ["C", "C"],
        ["D", "D"],
        ["", "reset"],
      ], value => updateCurrent({{ auditor1_selected_answer: value }}), false, "green");

      const notesBox = document.getElementById("notesBox");
      notesBox.value = row.auditor1_notes || "";
      notesBox.onchange = () => updateCurrent({{ auditor1_notes: notesBox.value }});
    }}

    function renderChoiceGroup(containerId, currentValue, options, onPick, allowToggle, activeClass = "") {{
      const container = document.getElementById(containerId);
      container.innerHTML = "";
      options.forEach(([value, label]) => {{
        const btn = document.createElement("button");
        btn.className = "option" + (activeClass ? ` ${{activeClass}}` : "") + (currentValue === value ? " active" : "");
        btn.textContent = label;
        btn.onclick = () => {{
          const next = allowToggle && currentValue === value ? "" : value;
          onPick(next);
        }};
        container.appendChild(btn);
      }});
    }}

    function exportCsv() {{
      const rows = state.rows.map(row => {{
        const copy = {{ ...row }};
        delete copy.image_browser_path;
        delete copy._idx;
        return copy;
      }});
      const fieldnames = Object.keys(rows[0] || {{}});
      const escapeCell = (value) => {{
        const text = String(value ?? "");
        return /[",\\n]/.test(text) ? '"' + text.replaceAll('"', '""') + '"' : text;
      }};
      const csv = [fieldnames.join(",")].concat(
        rows.map(row => fieldnames.map(name => escapeCell(row[name])).join(","))
      ).join("\\n");
      downloadBlob(csv, EXPORT_FILENAME, "text/csv;charset=utf-8;");
    }}

    function exportJson() {{
      const rows = state.rows.map(row => {{
        const copy = {{ ...row }};
        delete copy.image_browser_path;
        delete copy._idx;
        return copy;
      }});
      downloadBlob(JSON.stringify(rows, null, 2), "p2-gemini-mcq-ambiguity-audit-progress.json", "application/json");
    }}

    function downloadBlob(text, filename, type) {{
      const blob = new Blob([text], {{ type }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 500);
    }}

    function render() {{
      if (!currentRow() && filteredRows()[0]) state.currentId = filteredRows()[0].id;
      renderFilters();
      renderSidebar();
      renderMain();
    }}

    document.getElementById("filterReason").onchange = (e) => {{ state.filterReason = e.target.value; render(); }};
    document.getElementById("filterCategory").onchange = (e) => {{ state.filterCategory = e.target.value; render(); }};
    document.getElementById("filterMonth").onchange = (e) => {{ state.filterMonth = e.target.value; render(); }};
    document.getElementById("searchBox").oninput = (e) => {{ state.search = e.target.value; render(); }};
    document.getElementById("toggleHidden").onchange = (e) => {{ state.showHidden = e.target.checked; render(); }};
    document.getElementById("prevBtn").onclick = () => go(-1);
    document.getElementById("nextBtn").onclick = () => go(1);
    document.getElementById("markDoneBtn").onclick = () => {{ persistLocalDraft(); render(); }};
    document.getElementById("exportCsvBtn").onclick = exportCsv;
    document.getElementById("exportJsonBtn").onclick = exportJson;
    document.getElementById("clearLocalBtn").onclick = () => {{
      if (!confirm("确定清空浏览器本地缓存吗？")) return;
      localStorage.removeItem(STORAGE_KEY);
      window.location.reload();
    }};

    window.addEventListener("keydown", (e) => {{
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
      if (e.key === "ArrowLeft") go(-1);
      if (e.key === "ArrowRight") go(1);
      if (e.key.toLowerCase() === "c") updateCurrent({{ auditor1_clarity_label: "clear" }});
      if (e.key.toLowerCase() === "b") updateCurrent({{ auditor1_clarity_label: "borderline" }});
      if (e.key.toLowerCase() === "a") updateCurrent({{ auditor1_clarity_label: "ambiguous" }});
      if (e.key.toLowerCase() === "y") updateCurrent({{ auditor1_gold_should_stand: "yes" }});
      if (e.key.toLowerCase() === "n") updateCurrent({{ auditor1_gold_should_stand: "no" }});
      if (e.key.toLowerCase() === "u") updateCurrent({{ auditor1_gold_should_stand: "uncertain" }});
    }});

    loadLocalDraft();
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
