// static/js/auth.js
document.addEventListener('DOMContentLoaded', () => {
  const loginLink = document.getElementById('nav-login-link');
  const profileLink = document.getElementById('nav-profile-link');
  const logoutBtn = document.getElementById('logout-btn');

  function updateNav() {
    const token = localStorage.getItem('access_token');
    if (token) {
      if (loginLink) loginLink.classList.add('hidden');
      if (profileLink) profileLink.classList.remove('hidden');
      if (logoutBtn) logoutBtn.classList.remove('hidden');
    } else {
      if (loginLink) loginLink.classList.remove('hidden');
      if (profileLink) profileLink.classList.add('hidden');
      if (logoutBtn) logoutBtn.classList.add('hidden');
    }
  }

  updateNav();

  if (logoutBtn) {
    logoutBtn.addEventListener('click', () => {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      updateNav();
      window.location.href = '/';
    });
  }

  // handle login form
  const loginForm = document.getElementById('login-form');
  if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const email = document.getElementById('login-email').value.trim();
      const password = document.getElementById('login-password').value;
      try {
        const res = await fetch('/api/auth/login', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({email, password})
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.message || 'Login failed');
        localStorage.setItem('access_token', data.access_token);
        localStorage.setItem('refresh_token', data.refresh_token);
        updateNav();
        window.location.href = '/dashboard';
      } catch (err) {
        alert(err.message || 'Login error');
      }
    });
  }

  // handle register form
  const regForm = document.getElementById('register-form');
  if (regForm) {
    regForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const full_name = document.getElementById('reg-name').value.trim();
      const username = document.getElementById('reg-username').value.trim();
      const email = document.getElementById('reg-email').value.trim();
      const password = document.getElementById('reg-password').value;
      try {
        const res = await fetch('/api/auth/register', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({full_name, username, email, password})
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.message || 'Register failed');
        localStorage.setItem('access_token', data.access_token);
        localStorage.setItem('refresh_token', data.refresh_token);
        window.location.href = '/dashboard';
      } catch (err) {
        alert(err.message || 'Registration error');
      }
    });
  }

  // show/hide nav based on token at load
  updateNav();
});
