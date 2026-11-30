<?php
session_start();
$user = $_SESSION['user'] ?? null;
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GameVerse | Account</title><script src="https://cdn.tailwindcss.com"></script></head>
<body class="min-h-screen bg-slate-950 text-white flex items-center justify-center p-5">
<div class="w-full max-w-md rounded-2xl border border-purple-500/30 bg-slate-900 p-8 shadow-2xl">
<a href="index.html" class="text-purple-300 text-sm">← Back to GameVerse</a>
<h1 class="text-3xl font-bold mt-4 mb-2">GameVerse Account</h1>
<?php if ($user): ?>
<p class="text-slate-300 mb-5">You're signed in as <?= htmlspecialchars($user['name'], ENT_QUOTES, 'UTF-8') ?>.</p>
<button id="logout" class="w-full rounded-lg bg-purple-600 py-3 font-semibold">Log out</button>
<?php else: ?>
<div class="flex gap-3 my-5"><button id="loginTab" class="flex-1 rounded-lg bg-purple-600 py-2">Log in</button><button id="registerTab" class="flex-1 rounded-lg bg-slate-700 py-2">Create account</button></div>
<form id="accountForm" class="space-y-4">
<div id="nameWrap" class="hidden"><label class="block text-sm mb-1" for="name">Name</label><input id="name" class="w-full rounded-lg bg-slate-800 p-3" autocomplete="name"></div>
<div><label class="block text-sm mb-1" for="email">Email</label><input id="email" type="email" required class="w-full rounded-lg bg-slate-800 p-3" autocomplete="email"></div>
<div><label class="block text-sm mb-1" for="password">Password</label><input id="password" type="password" required minlength="8" class="w-full rounded-lg bg-slate-800 p-3" autocomplete="current-password"></div>
<button class="w-full rounded-lg bg-purple-600 py-3 font-semibold">Continue</button>
</form>
<?php endif; ?>
<p id="status" class="mt-4 text-sm text-purple-200" role="status"></p>
</div>
<script>
(() => {
  let mode = 'login';
  const form = document.getElementById('accountForm');
  const statusEl = document.getElementById('status');
  const nameInput = document.getElementById('name');
  const emailInput = document.getElementById('email');
  const passwordInput = document.getElementById('password');
  function setMode(next) {
    mode = next;
    document.getElementById('nameWrap')?.classList.toggle('hidden', mode !== 'register');
    document.getElementById('loginTab')?.classList.toggle('bg-purple-600', mode === 'login');
    document.getElementById('loginTab')?.classList.toggle('bg-slate-700', mode !== 'login');
    document.getElementById('registerTab')?.classList.toggle('bg-purple-600', mode === 'register');
    document.getElementById('registerTab')?.classList.toggle('bg-slate-700', mode !== 'register');
    passwordInput?.setAttribute('autocomplete', mode === 'login' ? 'current-password' : 'new-password');
    if (nameInput) nameInput.required = mode === 'register';
  }
  document.getElementById('loginTab')?.addEventListener('click', () => setMode('login'));
  document.getElementById('registerTab')?.addEventListener('click', () => setMode('register'));
  form?.addEventListener('submit', async event => {
    event.preventDefault();
    const payload = {email: emailInput.value.trim(), password: passwordInput.value};
    if (mode === 'register') payload.name = nameInput.value.trim();
    const submit = form.querySelector('button[type="submit"],button:not([type])');
    if (submit) submit.disabled = true;
    statusEl.textContent = 'Please wait...';
    try {
      const response = await fetch('backend/php/auth.php?action=' + mode, {
        method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)
      });
      const result = await response.json();
      if (!response.ok || !result.success) throw new Error(result.message || 'Authentication failed.');
      statusEl.textContent = result.message;
      window.location.reload();
    } catch (error) {
      statusEl.textContent = error.message || 'Could not reach the PHP backend. Check Apache, MySQL and the database.';
    } finally { if (submit) submit.disabled = false; }
  });
  document.getElementById('logout')?.addEventListener('click', async () => {
    try {
      const response = await fetch('backend/php/auth.php?action=logout', {method:'POST'});
      if (!response.ok) throw new Error('Logout failed.');
      window.location.reload();
    } catch (error) { statusEl.textContent = error.message; }
  });
})();
</script></body></html>
