from flask import Flask, request, jsonify, render_template_string
from datetime import datetime
import uuid

app = Flask(__name__)

# In-memory store
tasks = {}
users = {"demo@test.com": {"password": "demo1234", "name": "Demo User"}}
sessions = {}

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TaskFlow — QA Demo App</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
:root{--bg:#0f0f0d;--s1:#161614;--s2:#1c1c1a;--b1:#262624;--b2:#303030;--text:#f0efe8;--text2:#888;--accent:#e8d5a3;--green:#7ec88a;--red:#e07a7a;}
*{margin:0;padding:0;box-sizing:border-box;}
body{background:var(--bg);color:var(--text);font-family:'DM Sans',sans-serif;font-size:14px;min-height:100vh;}
nav{background:var(--s1);border-bottom:0.5px solid var(--b1);padding:0 5vw;height:52px;display:flex;align-items:center;justify-content:space-between;}
.logo{font-family:'DM Mono',monospace;font-size:13px;color:var(--accent);}
.nav-user{font-family:'DM Mono',monospace;font-size:11px;color:var(--text2);}
.container{max-width:860px;margin:0 auto;padding:40px 5vw;}
h1{font-size:24px;font-weight:500;margin-bottom:4px;}
.sub{font-size:13px;color:var(--text2);margin-bottom:32px;}
.add-form{display:flex;gap:10px;margin-bottom:28px;}
.add-form input{flex:1;background:var(--s1);border:0.5px solid var(--b1);border-radius:8px;padding:10px 14px;font-family:'DM Sans',sans-serif;font-size:14px;color:var(--text);outline:none;}
.add-form input:focus{border-color:var(--b2);}
.add-form select{background:var(--s1);border:0.5px solid var(--b1);border-radius:8px;padding:10px 14px;font-family:'DM Mono',monospace;font-size:11px;color:var(--text2);outline:none;cursor:pointer;}
.add-form button{background:var(--accent);color:#0f0f0d;border:none;border-radius:8px;padding:10px 22px;font-family:'DM Sans',sans-serif;font-size:13px;font-weight:500;cursor:pointer;transition:opacity .2s;}
.add-form button:hover{opacity:.8;}
.filters{display:flex;gap:8px;margin-bottom:20px;}
.filter-btn{font-family:'DM Mono',monospace;font-size:10px;padding:5px 14px;border-radius:20px;border:0.5px solid var(--b1);background:transparent;color:var(--text2);cursor:pointer;transition:all .2s;letter-spacing:.06em;}
.filter-btn.active,.filter-btn:hover{background:var(--s2);color:var(--accent);border-color:var(--b2);}
.task-list{display:flex;flex-direction:column;gap:8px;}
.task{background:var(--s1);border:0.5px solid var(--b1);border-radius:10px;padding:14px 16px;display:flex;align-items:center;gap:14px;transition:border-color .2s;}
.task:hover{border-color:var(--b2);}
.task.done{opacity:.5;}
.task-check{width:18px;height:18px;border-radius:5px;border:0.5px solid var(--b2);background:transparent;cursor:pointer;flex-shrink:0;display:flex;align-items:center;justify-content:center;transition:all .2s;}
.task-check.checked{background:var(--green);border-color:var(--green);}
.task-title{flex:1;font-size:14px;}
.task.done .task-title{text-decoration:line-through;color:var(--text2);}
.priority{font-family:'DM Mono',monospace;font-size:9px;padding:2px 8px;border-radius:4px;letter-spacing:.06em;}
.p-high{background:rgba(224,122,122,.1);color:var(--red);}
.p-medium{background:rgba(232,213,163,.1);color:var(--accent);}
.p-low{background:rgba(126,200,138,.1);color:var(--green);}
.task-date{font-family:'DM Mono',monospace;font-size:10px;color:var(--text2);}
.delete-btn{background:transparent;border:none;color:var(--b2);cursor:pointer;font-size:16px;transition:color .2s;padding:0 4px;}
.delete-btn:hover{color:var(--red);}
.empty{text-align:center;padding:60px 0;color:var(--text2);font-family:'DM Mono',monospace;font-size:12px;letter-spacing:.1em;}
.stats-row{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:28px;}
.stat{background:var(--s1);border:0.5px solid var(--b1);border-radius:8px;padding:14px;text-align:center;}
.stat-n{font-size:22px;font-weight:500;color:var(--accent);}
.stat-l{font-family:'DM Mono',monospace;font-size:9px;color:var(--text2);letter-spacing:.12em;margin-top:2px;}
</style>
</head>
<body>
<nav>
  <span class="logo">TaskFlow</span>
  <span class="nav-user" id="navUser">demo@test.com</span>
</nav>
<div class="container">
  <h1>My Tasks</h1>
  <p class="sub">A simple task manager — built as a QA demo app.</p>

  <div class="stats-row" id="statsRow">
    <div class="stat"><div class="stat-n" id="statTotal">0</div><div class="stat-l">TOTAL</div></div>
    <div class="stat"><div class="stat-n" id="statDone">0</div><div class="stat-l">DONE</div></div>
    <div class="stat"><div class="stat-n" id="statPending">0</div><div class="stat-l">PENDING</div></div>
  </div>

  <div class="add-form">
    <input type="text" id="taskInput" placeholder="Add a new task..." maxlength="120">
    <select id="prioritySelect">
      <option value="medium">Medium</option>
      <option value="high">High</option>
      <option value="low">Low</option>
    </select>
    <button onclick="addTask()">Add task</button>
  </div>

  <div class="filters">
    <button class="filter-btn active" onclick="setFilter('all',this)">All</button>
    <button class="filter-btn" onclick="setFilter('pending',this)">Pending</button>
    <button class="filter-btn" onclick="setFilter('done',this)">Done</button>
    <button class="filter-btn" onclick="setFilter('high',this)">High priority</button>
  </div>

  <div class="task-list" id="taskList"></div>
</div>

<script>
let filter='all';
async function load(){
  const r=await fetch('/api/tasks');
  const data=await r.json();
  render(data.tasks);
  updateStats(data.tasks);
}
function render(tasks){
  const list=document.getElementById('taskList');
  const filtered=tasks.filter(t=>{
    if(filter==='pending') return !t.done;
    if(filter==='done') return t.done;
    if(filter==='high') return t.priority==='high';
    return true;
  });
  if(!filtered.length){list.innerHTML='<div class="empty">no tasks found</div>';return;}
  list.innerHTML=filtered.map(t=>`
    <div class="task ${t.done?'done':''}" id="task-${t.id}">
      <div class="task-check ${t.done?'checked':''}" onclick="toggle('${t.id}')">
        ${t.done?'<svg width="10" height="10" viewBox="0 0 10 10"><polyline points="1.5,5 4,7.5 8.5,2.5" fill="none" stroke="#0f0f0d" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>':''}
      </div>
      <span class="task-title">${escHtml(t.title)}</span>
      <span class="priority p-${t.priority}">${t.priority}</span>
      <span class="task-date">${t.created_at}</span>
      <button class="delete-btn" onclick="del('${t.id}')">×</button>
    </div>`).join('');
}
function updateStats(tasks){
  document.getElementById('statTotal').textContent=tasks.length;
  document.getElementById('statDone').textContent=tasks.filter(t=>t.done).length;
  document.getElementById('statPending').textContent=tasks.filter(t=>!t.done).length;
}
function escHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
async function addTask(){
  const inp=document.getElementById('taskInput');
  const pri=document.getElementById('prioritySelect').value;
  if(!inp.value.trim()) return;
  await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:inp.value.trim(),priority:pri})});
  inp.value='';load();
}
async function toggle(id){
  await fetch(`/api/tasks/${id}/toggle`,{method:'PATCH'});load();
}
async function del(id){
  await fetch(`/api/tasks/${id}`,{method:'DELETE'});load();
}
function setFilter(f,btn){
  filter=f;
  document.querySelectorAll('.filter-btn').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');
  load();
}
document.getElementById('taskInput').addEventListener('keydown',e=>{if(e.key==='Enter')addTask();});
load();
</script>
</body>
</html>"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    return jsonify({"tasks": list(tasks.values()), "count": len(tasks)})

@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or not data.get('title', '').strip():
        return jsonify({"error": "Title is required"}), 400
    if len(data['title']) > 120:
        return jsonify({"error": "Title too long"}), 400
    priority = data.get('priority', 'medium')
    if priority not in ('low', 'medium', 'high'):
        return jsonify({"error": "Invalid priority"}), 400
    task = {
        "id": str(uuid.uuid4()),
        "title": data['title'].strip(),
        "priority": priority,
        "done": False,
        "created_at": datetime.now().strftime("%d %b %Y")
    }
    tasks[task['id']] = task
    return jsonify(task), 201

@app.route('/api/tasks/<task_id>/toggle', methods=['PATCH'])
def toggle_task(task_id):
    if task_id not in tasks:
        return jsonify({"error": "Task not found"}), 404
    tasks[task_id]['done'] = not tasks[task_id]['done']
    return jsonify(tasks[task_id])

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    if task_id not in tasks:
        return jsonify({"error": "Task not found"}), 404
    deleted = tasks.pop(task_id)
    return jsonify({"deleted": deleted['id']})

@app.route('/api/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    if task_id not in tasks:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(tasks[task_id])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
