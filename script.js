const form = document.getElementById('form');
const input = document.getElementById('text');
const list = document.getElementById('list');
const api = form.dataset.api;

function add(text) {
  const li = document.createElement('li');
  li.textContent = text; // textContent защищает от XSS
  list.appendChild(li);
}

async function load() {
  try {
    const res = await fetch(api);
    if (!res.ok) throw new Error();
    list.innerHTML = '';
    (await res.json()).forEach(add);
  } catch {
    list.innerHTML = '';
    add('Нет связи с сервером. Запустите server.py');
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  try {
    const res = await fetch(api, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
    if (!res.ok) throw new Error();
    input.value = '';
    load();
  } catch {
    alert('Не удалось отправить');
  }
});

load();
