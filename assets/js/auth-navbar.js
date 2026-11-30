/* GameVerse shared PHP-session navbar account control. */
(() => {
  const nav = document.querySelector('.gv-nav');
  if (!nav) return;

  const escapeText = (value) => String(value ?? '');
  const loginLinks = [...nav.querySelectorAll('a[href="login.php"]')];

  fetch('backend/php/auth.php?action=me', {
    credentials: 'same-origin',
    headers: { 'Accept': 'application/json' }
  })
    .then(response => response.ok ? response.json() : null)
    .then(result => {
      if (!result || !result.success || !result.user) return;
      const user = result.user;
      const name = escapeText(user.name);
      const email = escapeText(user.email);
      const initial = (name.trim().charAt(0) || 'U').toUpperCase();

      loginLinks.forEach(link => {
        if (link.closest('.gv-nav-links')) {
          const wrapper = document.createElement('div');
          wrapper.className = 'gv-account-wrap';
          wrapper.style.cssText = 'position:relative;display:inline-flex;align-items:center;';
          const button = document.createElement('button');
          button.type = 'button';
          button.className = 'gv-account-button';
          button.setAttribute('aria-label', 'Account menu');
          button.setAttribute('aria-expanded', 'false');
          button.style.cssText = 'display:flex;align-items:center;gap:9px;background:rgba(124,58,237,.95);color:white;padding:6px 13px 6px 7px;border-radius:999px;font-weight:600;';
          const avatar = document.createElement('span');
          avatar.textContent = initial;
          avatar.style.cssText = 'display:inline-flex;width:34px;height:34px;align-items:center;justify-content:center;border-radius:50%;background:#fff;color:#6d28d9;font-weight:800;';
          const label = document.createElement('span');
          label.textContent = name;
          button.append(avatar, label);

          const menu = document.createElement('div');
          menu.className = 'gv-account-menu';
          menu.hidden = true;
          menu.style.cssText = 'position:absolute;right:0;top:calc(100% + 10px);z-index:1000;min-width:230px;padding:14px;border:1px solid rgba(168,85,247,.45);border-radius:12px;background:#111827;color:white;box-shadow:0 12px 30px rgba(0,0,0,.35);';
          const accountName = document.createElement('div');
          accountName.textContent = name;
          accountName.style.cssText = 'font-weight:700;overflow-wrap:anywhere;';
          const accountEmail = document.createElement('div');
          accountEmail.textContent = email;
          accountEmail.style.cssText = 'font-size:12px;color:#c4b5fd;margin:3px 0 12px;overflow-wrap:anywhere;';
          const logout = document.createElement('button');
          logout.type = 'button';
          logout.textContent = 'Log out';
          logout.style.cssText = 'width:100%;text-align:left;padding:8px 10px;border-radius:8px;background:#6d28d9;color:white;';
          logout.addEventListener('click', async () => {
            logout.disabled = true;
            logout.textContent = 'Logging out...';
            try {
              const response = await fetch('backend/php/auth.php?action=logout', {
                method: 'POST', credentials: 'same-origin'
              });
              const data = await response.json();
              if (!response.ok || !data.success) throw new Error(data.message || 'Logout failed.');
              window.location.reload();
            } catch (error) {
              logout.disabled = false;
              logout.textContent = 'Try logging out again';
              console.error('GameVerse logout error:', error);
            }
          });
          menu.append(accountName, accountEmail, logout);
          button.addEventListener('click', () => {
            menu.hidden = !menu.hidden;
            button.setAttribute('aria-expanded', String(!menu.hidden));
          });
          document.addEventListener('click', event => {
            if (!wrapper.contains(event.target)) {
              menu.hidden = true;
              button.setAttribute('aria-expanded', 'false');
            }
          });
          wrapper.append(button, menu);
          link.replaceWith(wrapper);
        } else {
          link.textContent = `Account: ${name} · Log out`;
          link.href = '#';
          link.addEventListener('click', async event => {
            event.preventDefault();
            try {
              const response = await fetch('backend/php/auth.php?action=logout', {
                method: 'POST', credentials: 'same-origin'
              });
              if (response.ok) window.location.reload();
            } catch (error) {
              console.error('GameVerse logout error:', error);
            }
          });
        }
      });
    })
    .catch(error => console.warn('GameVerse account status unavailable:', error));
})();
