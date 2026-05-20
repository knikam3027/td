async function api(path, method = 'GET', body) {
  const opts = { method, headers: {} };
  if (body) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(path, opts);
  if (res.status === 204) return null;
  return res.json();
}

async function load() {
  const list = await api('/api/todos');
  const ul = document.getElementById('todoList');
  ul.innerHTML = '';
  for (const item of list) {
    const li = document.createElement('li');
    li.className = 'todo-item';
    li.dataset.id = item.id;
    li.innerHTML = `
      <label>
        <input type="checkbox" ${item.completed ? 'checked' : ''} />
        <span class="title">${escapeHtml(item.title)}</span>
      </label>
      <button class="del">✕</button>
    `;
    ul.appendChild(li);
  }
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":"&#39;"})[c]);
}

document.addEventListener('click', async (e) => {
  if (e.target.id === 'addBtn') {
    const input = document.getElementById('newTitle');
    const title = input.value.trim();
    if (!title) return;
    await api('/api/todos', 'POST', { title });
    input.value = '';
    load();
    return;
  }
  if (e.target.classList.contains('del')) {
    const li = e.target.closest('li');
    const id = li.dataset.id;
    await api(`/api/todos/${id}`, 'DELETE');
    load();
    return;
  }
  if (e.target.tagName === 'INPUT' && e.target.type === 'checkbox') {
    const li = e.target.closest('li');
    const id = li.dataset.id;
    const completed = e.target.checked;
    await api(`/api/todos/${id}`, 'PUT', { completed });
    load();
    return;
  }
});

document.getElementById('newTitle').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') document.getElementById('addBtn').click();
});

window.addEventListener('load', load);
