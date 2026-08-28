const API_BASE = '/api';
const page = document.body.dataset.page;

document.querySelector(`[data-nav="${page}"]`)?.classList.add('is-current');
document.querySelectorAll('[data-year]').forEach((node) => { node.textContent = new Date().getFullYear(); });

const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.site-nav');
menuButton?.addEventListener('click', () => {
    const open = menuButton.getAttribute('aria-expanded') === 'true';
    menuButton.setAttribute('aria-expanded', String(!open));
    navigation.classList.toggle('is-open', !open);
});

const revealObserver = 'IntersectionObserver' in window
    ? new IntersectionObserver((entries) => entries.forEach((entry) => {
        if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            revealObserver.unobserve(entry.target);
        }
    }), { threshold: .1 })
    : null;
document.querySelectorAll('.reveal').forEach((node) => revealObserver ? revealObserver.observe(node) : node.classList.add('is-visible'));

function escapeHtml(value) {
    return String(value).replace(/[&<>'"]/g, (character) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' })[character]);
}

function splitTitle(rawTitle) {
    const match = String(rawTitle).match(/^(.*)\s\((\d{4})\)$/);
    return match ? { title: match[1], year: match[2] } : { title: rawTitle, year: '' };
}

function loadingMarkup(label = 'Ouverture des archives…') {
    return `<div class="loading-state"><span class="loader"></span><p>${label}</p></div>`;
}

function errorMarkup(message) {
    return `<div class="error-state"><strong>Archives momentanément indisponibles</strong><p>${escapeHtml(message)}</p></div>`;
}

async function fetchJson(path) {
    const response = await fetch(`${API_BASE}${path}`, { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(response.status === 404 ? 'Aucun résultat trouvé.' : `Erreur du serveur (${response.status}).`);
    return response.json();
}

function rankingMarkup(items, mode) {
    if (!items.length) return '<div class="empty-state"><p>Aucun film ne correspond à cette sélection.</p></div>';
    return items.map((movie, index) => {
        const parsed = splitTitle(movie.title);
        const genres = Array.isArray(movie.genres) ? movie.genres.join(' · ') : (movie.genre || 'Genre non renseigné');
        const metric = mode === 'score'
            ? `<div class="rating-count"><strong>${Number(movie.numberOfRatings).toLocaleString('fr-FR')}</strong><span>notes</span></div><div class="rating-score"><strong>${Number(movie.averageRating).toFixed(2)}</strong><br><span aria-label="sur 5">★ / 5</span></div>`
            : `<div class="rating-count"><strong>${Number(movie.numberOfRatings).toLocaleString('fr-FR')}</strong><span>notes reçues</span></div><div class="rating-score"><strong>↗</strong></div>`;
        return `<article class="ranking-row"><span class="ranking-number">${String(index + 1).padStart(2, '0')}</span><div class="ranking-title"><h3>${escapeHtml(parsed.title)}</h3><p>${escapeHtml([parsed.year, genres].filter(Boolean).join(' · '))}</p></div>${metric}</article>`;
    }).join('');
}

async function loadMostRated() {
    const container = document.querySelector('#most-rated-results');
    if (!container) return;
    try {
        const movies = await fetchJson('/agg/most-rated');
        container.innerHTML = rankingMarkup(movies, 'count');
    } catch (error) {
        container.innerHTML = errorMarkup(`${error.message} Vérifiez que les conteneurs API et MongoDB sont démarrés.`);
    }
}

const userForm = document.querySelector('#user-form');
userForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const input = userForm.querySelector('#user-id');
    const message = userForm.querySelector('#user-form-message');
    const section = document.querySelector('#genre-profile');
    const bars = document.querySelector('#genre-bars');
    const userId = Number(input.value);
    message.classList.remove('is-error');
    if (!Number.isInteger(userId) || userId < 1 || userId > 610) {
        message.textContent = 'Choisissez un identifiant compris entre 1 et 610.';
        message.classList.add('is-error');
        return;
    }
    section.classList.remove('is-hidden');
    bars.innerHTML = loadingMarkup('Recherche de la fiche spectateur…');
    document.querySelector('#spectator-id').textContent = `Nº ${userId}`;
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
    try {
        const genres = await fetchJson(`/agg/users/${userId}/favorite-genres`);
        if (!genres.length) {
            bars.innerHTML = '<div class="empty-state"><p>Aucune note trouvée pour cet utilisateur.</p></div>';
            return;
        }
        const maxScore = Math.max(...genres.map((item) => Number(item.averageRating)), 5);
        bars.innerHTML = genres.map((item) => `<article class="genre-bar"><span class="genre-bar-name">${escapeHtml(item.genre)}</span><div class="bar-track"><div class="bar-fill" data-width="${(Number(item.averageRating) / maxScore) * 100}%"></div></div><span class="genre-bar-score">${Number(item.averageRating).toFixed(2)}</span><small>${Number(item.numberOfRatings).toLocaleString('fr-FR')} note${Number(item.numberOfRatings) > 1 ? 's' : ''}</small></article>`).join('');
        requestAnimationFrame(() => document.querySelectorAll('.bar-fill').forEach((bar) => { bar.style.width = bar.dataset.width; }));
        message.textContent = `Profil du spectateur Nº ${userId} chargé.`;
    } catch (error) {
        bars.innerHTML = errorMarkup(error.message);
        message.textContent = 'Impossible de charger ce profil.';
        message.classList.add('is-error');
    }
});

const movieGenres = ['Action','Adventure','Animation','Children','Comedy','Crime','Documentary','Drama','Fantasy','Film-Noir','Horror','IMAX','Musical','Mystery','Romance','Sci-Fi','Thriller','War','Western'];
const genreNames = { Action:'Action', Adventure:'Aventure', Animation:'Animation', Children:'Enfants', Comedy:'Comédie', Crime:'Policier', Documentary:'Documentaire', Drama:'Drame', Fantasy:'Fantastique', 'Film-Noir':'Film noir', Horror:'Horreur', IMAX:'IMAX', Musical:'Comédie musicale', Mystery:'Mystère', Romance:'Romance', 'Sci-Fi':'Science-fiction', Thriller:'Thriller', War:'Guerre', Western:'Western' };
const genreSelect = document.querySelector('#genre-select');
if (genreSelect) genreSelect.insertAdjacentHTML('beforeend', movieGenres.map((genre) => `<option value="${genre}">${genreNames[genre]}</option>`).join(''));

const genreForm = document.querySelector('#genre-form');
genreForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const genre = genreSelect.value;
    const message = document.querySelector('#genre-form-message');
    const section = document.querySelector('#genre-results-section');
    const container = document.querySelector('#genre-results');
    message.classList.remove('is-error');
    if (!genre) {
        message.textContent = 'Sélectionnez un genre avant de consulter le classement.';
        message.classList.add('is-error');
        return;
    }
    section.classList.remove('is-hidden');
    document.querySelector('#selected-genre-title').textContent = `Top 10 · ${genreNames[genre]}`;
    container.innerHTML = loadingMarkup('Sélection des meilleures œuvres…');
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
    try {
        const movies = await fetchJson(`/agg/top-by-genre/${encodeURIComponent(genre)}`);
        container.innerHTML = rankingMarkup(movies, 'score');
        message.textContent = `Classement ${genreNames[genre]} chargé.`;
    } catch (error) {
        container.innerHTML = errorMarkup(error.message);
        message.textContent = 'Impossible de charger ce classement.';
        message.classList.add('is-error');
    }
});

if (page === 'top_films') loadMostRated();
