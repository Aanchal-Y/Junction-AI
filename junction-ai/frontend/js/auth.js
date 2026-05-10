/* Auth — login + signup form handlers */

function bindSignupForm() {
  const form = document.getElementById("signupForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearErrors(form);
    const submitBtn = form.querySelector("button[type=submit]");
    const original = submitBtn.innerHTML;
    submitBtn.innerHTML = '<span class="spinner"></span>&nbsp;Creating…';
    submitBtn.disabled = true;

    const fd = new FormData(form);
    const body = {
      username: fd.get("username")?.trim(),
      email: fd.get("email")?.trim().toLowerCase(),
      password: fd.get("password"),
    };
    const confirm = fd.get("confirm");

    if (!body.username || body.username.length < 3) {
      showError(form, "username", "At least 3 characters");
      restore(submitBtn, original); return;
    }
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(body.email)) {
      showError(form, "email", "Invalid email");
      restore(submitBtn, original); return;
    }
    if (!body.password || body.password.length < 6) {
      showError(form, "password", "At least 6 characters");
      restore(submitBtn, original); return;
    }
    if (body.password !== confirm) {
      showError(form, "confirm", "Passwords do not match");
      restore(submitBtn, original); return;
    }

    try {
      const res = await API.signup(body);
      Auth.login(res.token, res.user);
      Toast.success("Welcome to Junction AI ✦");
      setTimeout(() => { window.location.href = "/dashboard"; }, 700);
    } catch (err) {
      Toast.error(err.message);
      restore(submitBtn, original);
    }
  });
}

function bindLoginForm() {
  const form = document.getElementById("loginForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearErrors(form);
    const submitBtn = form.querySelector("button[type=submit]");
    const original = submitBtn.innerHTML;
    submitBtn.innerHTML = '<span class="spinner"></span>&nbsp;Signing in…';
    submitBtn.disabled = true;

    const fd = new FormData(form);
    const body = {
      email: fd.get("email")?.trim().toLowerCase(),
      password: fd.get("password"),
    };
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(body.email)) {
      showError(form, "email", "Invalid email");
      restore(submitBtn, original); return;
    }
    if (!body.password) {
      showError(form, "password", "Password required");
      restore(submitBtn, original); return;
    }

    try {
      const res = await API.login(body);
      Auth.login(res.token, res.user);
      Toast.success(`Welcome back, ${res.user.username}`);
      const params = new URLSearchParams(window.location.search);
      const next = params.get("next") || "/dashboard";
      setTimeout(() => { window.location.href = next; }, 700);
    } catch (err) {
      Toast.error(err.message);
      restore(submitBtn, original);
    }
  });
}

function showError(form, fieldName, msg) {
  const field = form.querySelector(`[data-field="${fieldName}"]`);
  if (!field) return;
  field.classList.add("error");
  const errEl = field.querySelector(".field__error");
  if (errEl) errEl.textContent = msg;
}
function clearErrors(form) {
  form.querySelectorAll(".field.error").forEach(f => f.classList.remove("error"));
}
function restore(btn, html) { btn.innerHTML = html; btn.disabled = false; }

document.addEventListener("DOMContentLoaded", () => {
  bindSignupForm();
  bindLoginForm();
});
