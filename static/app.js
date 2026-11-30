let currentItems = [];
function showMsg(text, isErr = false) {
    const b = document.getElementById('alertBox');
    b.textContent = text;
    b.className = 'msg ' + (isErr ? 'err' : 'ok');
    setTimeout(() => { b.className = 'msg'; }, 4000);
}
function switchTab(tab) {
    const isL = tab === 'login';
    document.getElementById('loginForm').classList.toggle('hidden', !isL);
    document.getElementById('registerForm').classList.toggle('hidden', isL);
    document.getElementById('tabLogin').classList.toggle('active', isL);
    document.getElementById('tabRegister').classList.toggle('active', !isL);
}
async function checkSession() {
    const res = await fetch('/api/auth/me');
    const d = await res.json();
    if (d.authenticated) {
        document.getElementById('authSection').classList.add('hidden');
        document.getElementById('appSection').classList.remove('hidden');
        document.getElementById('userDisplay').textContent = `${d.user.full_name} (@${d.user.username})`;
        document.getElementById('expDate').valueAsDate = new Date();
        loadExpenses();
    } else {
        document.getElementById('authSection').classList.remove('hidden');
        document.getElementById('appSection').classList.add('hidden');
    }
}
async function handleRegister(e) {
    e.preventDefault();
    const res = await fetch('/api/auth/register', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({full_name: document.getElementById('regFullName').value, username: document.getElementById('regUser').value, password: document.getElementById('regPass').value})
    });
    const d = await res.json();
    if (!res.ok) return showMsg(d.error || 'Lỗi đăng ký', true);
    showMsg(d.message);
    document.getElementById('loginUser').value = document.getElementById('regUser').value;
    switchTab('login');
}
async function handleLogin(e) {
    e.preventDefault();
    const res = await fetch('/api/auth/login', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username: document.getElementById('loginUser').value, password: document.getElementById('loginPass').value})
    });
    const d = await res.json();
    if (!res.ok) return showMsg(d.error || 'Lỗi đăng nhập', true);
    showMsg(d.message);
    checkSession();
}
async function handleLogout() { await fetch('/api/auth/logout', {method:'POST'}); checkSession(); }
function esc(s) { return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
async function loadExpenses() {
    const res = await fetch('/api/expenses');
    if (!res.ok) return;
    const d = await res.json();
    currentItems = d.items || [];
    document.getElementById('totalDisplay').textContent = Number(d.total || 0).toLocaleString('vi-VN') + ' đ';
    const tb = document.getElementById('expenseTableBody');
    if (!currentItems.length) { tb.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#64748b;">Chưa có khoản chi nào.</td></tr>'; return; }
    tb.innerHTML = currentItems.map(x => `<tr><td>${x.expense_date}</td><td><strong>${esc(x.title)}</strong></td><td>${esc(x.category)}</td><td style="font-weight:600;color:#0f3460;">${Number(x.amount).toLocaleString('vi-VN')} đ</td><td>${esc(x.note||'')}</td><td><button class="btn btn-edit" onclick="startEdit(${x.id})">Sửa</button><button class="btn btn-danger" onclick="deleteExpense(${x.id})">Xóa</button></td></tr>`).join('');
}
async function handleSaveExpense(e) {
    e.preventDefault();
    const id = document.getElementById('expId').value;
    const payload = {title: document.getElementById('expTitle').value, category: document.getElementById('expCategory').value, amount: Number(document.getElementById('expAmount').value), expense_date: document.getElementById('expDate').value, note: document.getElementById('expNote').value};
    const res = await fetch(id ? `/api/expenses/${id}` : '/api/expenses', {method: id ? 'PUT' : 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)});
    const d = await res.json();
    if (!res.ok) return showMsg(d.error || 'Lỗi lưu', true);
    showMsg(d.message); resetForm(); loadExpenses();
}
function startEdit(id) {
    const x = currentItems.find(i => i.id === id); if (!x) return;
    document.getElementById('expId').value = x.id; document.getElementById('expTitle').value = x.title; document.getElementById('expCategory').value = x.category;
    document.getElementById('expAmount').value = x.amount; document.getElementById('expDate').value = x.expense_date; document.getElementById('expNote').value = x.note || '';
    document.getElementById('formTitle').textContent = 'Cập nhật khoản chi #' + x.id; document.getElementById('saveBtn').textContent = 'Cập nhật';
    document.getElementById('cancelEditBtn').classList.remove('hidden');
}
function resetForm() {
    document.getElementById('expId').value = ''; document.getElementById('expTitle').value = ''; document.getElementById('expAmount').value = ''; document.getElementById('expNote').value = '';
    document.getElementById('expDate').valueAsDate = new Date(); document.getElementById('formTitle').textContent = 'Thêm khoản chi tiêu mới';
    document.getElementById('saveBtn').textContent = 'Lưu khoản chi'; document.getElementById('cancelEditBtn').classList.add('hidden');
}
async function deleteExpense(id) {
    if (!confirm('Xóa khoản chi này?')) return;
    const res = await fetch(`/api/expenses/${id}`, {method:'DELETE'});
    const d = await res.json();
    if (!res.ok) return showMsg(d.error || 'Lỗi xóa', true);
    showMsg(d.message); loadExpenses();
}
checkSession();
