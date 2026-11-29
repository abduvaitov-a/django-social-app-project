/*
 * Небольшой JavaScript сайта (без фреймворков).
 * 1. Переключение светлой/тёмной темы
 * 2. Всплывающие уведомления (toast)
 * 3. AJAX-формы: лайки, подписки, комментарии - без перезагрузки страницы
 * 4. Кнопка «Поделиться» и превью картинки при загрузке
 *
 * Все AJAX-формы - это обычные <form method="post">. Если JS отключён,
 * они отправятся как обычно и сервер сделает redirect. JS лишь перехватывает отправку.
 */

// ---------- 1. Тема ----------
function setTheme(theme) {
    document.documentElement.setAttribute('data-bs-theme', theme);
    localStorage.setItem('theme', theme);
    document.querySelectorAll('[data-theme-icon]').forEach(icon => {
        icon.className = theme === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
    });
}

document.querySelectorAll('[data-theme-toggle]').forEach(button => {
    button.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-bs-theme');
        setTheme(current === 'dark' ? 'light' : 'dark');
    });
});
setTheme(document.documentElement.getAttribute('data-bs-theme') || 'light');


// ---------- 2. Уведомления ----------
function showToast(text, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-bg-${type}`;
    toast.innerHTML = `<div class="d-flex"><div class="toast-body"></div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
    toast.querySelector('.toast-body').textContent = text;
    container.appendChild(toast);
    new bootstrap.Toast(toast, {delay: 3500}).show();
    toast.addEventListener('hidden.bs.toast', () => toast.remove());
}

// Сообщения Django (messages) уже лежат на странице - просто показываем их
document.querySelectorAll('.toast[data-auto]').forEach(el => new bootstrap.Toast(el, {delay: 4000}).show());


// ---------- 3. AJAX-формы ----------
async function sendForm(form) {
    const response = await fetch(form.action, {
        method: 'POST',
        body: new FormData(form),  // внутри уже есть csrfmiddlewaretoken из {% csrf_token %}
        headers: {'X-Requested-With': 'XMLHttpRequest'},  // по этому заголовку Django понимает, что нужен JSON
    });

    // Неавторизованного пользователя login_required перенаправит на страницу входа
    if (response.redirected) {
        window.location.href = response.url;
        return null;
    }
    const data = await response.json();
    if (!response.ok) {
        showToast(data.error || 'Что-то пошло не так', 'danger');
        return null;
    }
    return data;
}

const ajaxHandlers = {
    // Лайк / дизлайк
    vote(form, data) {
        const bar = form.closest('[data-vote-bar]');
        bar.querySelector('[data-likes]').textContent = data.likes;
        bar.querySelector('[data-dislikes]').textContent = data.dislikes;
        bar.querySelector('.vote-btn.like').classList.toggle('active', data.liked);
        bar.querySelector('.vote-btn.dislike').classList.toggle('active', data.disliked);
        const button = form.querySelector('button');
        button.classList.remove('pop');
        void button.offsetWidth;  // перезапуск анимации
        button.classList.add('pop');
    },

    // Подписка / отписка
    follow(form, data) {
        const button = form.querySelector('button');
        button.classList.toggle('btn-primary', !data.following);
        button.classList.toggle('btn-outline-secondary', data.following);
        button.innerHTML = data.following
            ? '<i class="bi bi-check2"></i> Вы подписаны'
            : '<i class="bi bi-plus-lg"></i> Подписаться';
        document.querySelectorAll('[data-followers-count]').forEach(el => el.textContent = data.followers);
        showToast(data.following ? 'Вы подписались на автора' : 'Вы отписались');
    },

    // Новый комментарий
    comment(form, data) {
        const list = document.getElementById('comment-list');
        list.insertAdjacentHTML('beforeend', data.html);
        document.getElementById('no-comments')?.remove();
        document.querySelectorAll('[data-comments-count]').forEach(el => el.textContent = data.count);
        form.reset();
    },

    // Удаление комментария
    'delete-comment'(form, data) {
        form.closest('.comment').remove();
        document.querySelectorAll('[data-comments-count]').forEach(el => el.textContent = data.count);
        showToast('Комментарий удалён');
    },
};

// Один обработчик на весь документ: работает и для комментариев, добавленных позже через AJAX
document.addEventListener('submit', async event => {
    const form = event.target;
    const handler = ajaxHandlers[form.dataset.ajax];
    if (!handler) return;  // обычная форма - пусть отправляется как есть

    event.preventDefault();
    if (form.dataset.confirm && !confirm(form.dataset.confirm)) return;

    const button = form.querySelector('[type="submit"], button');
    button.disabled = true;
    try {
        const data = await sendForm(form);
        if (data) handler(form, data);
    } catch (error) {
        showToast('Нет соединения с сервером', 'danger');
    } finally {
        button.disabled = false;
    }
});


// ---------- 4. Поделиться и превью картинки ----------
document.querySelectorAll('[data-share]').forEach(button => {
    button.addEventListener('click', async () => {
        const url = window.location.href;
        if (navigator.share) {
            navigator.share({title: document.title, url}).catch(() => {});
        } else {
            await navigator.clipboard.writeText(url);
            showToast('Ссылка скопирована');
        }
    });
});

document.querySelectorAll('[data-preview-target]').forEach(input => {
    input.addEventListener('change', () => {
        const file = input.files[0];
        const box = document.querySelector(input.dataset.previewTarget);
        if (!file || !box) return;
        box.innerHTML = '';
        const img = document.createElement('img');
        img.src = URL.createObjectURL(file);
        box.appendChild(img);
    });
});
