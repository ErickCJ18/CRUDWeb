// =============================================
//  CREDENCIALES DE LOGIN (usuario / contraseña)
// =============================================
const USERS = {
    "admin": "admin123",
    "usuario": "pass1234"
};

// =============================================
//  LOGIN
// =============================================
document.getElementById('login-btn').addEventListener('click', function () {
    doLogin();
});

// También permite hacer login con Enter
['login-user', 'login-pass'].forEach(id => {
    document.getElementById(id).addEventListener('keydown', function (e) {
        if (e.key === 'Enter') doLogin();
    });
});

function doLogin() {
    const user = document.getElementById('login-user').value.trim();
    const pass = document.getElementById('login-pass').value;
    const errEl = document.getElementById('login-error');

    if (USERS[user] && USERS[user] === pass) {
        localStorage.setItem('logged_user', user);
        document.getElementById('login-screen').style.display = 'none';
        document.getElementById('app-screen').style.display = 'block';
        errEl.style.display = 'none';
        initApp();
    } else {
        errEl.style.display = 'block';
    }
}

// =============================================
//  LOGOUT
// =============================================
document.getElementById('logout-btn').addEventListener('click', function () {
    localStorage.removeItem('logged_user');
    document.getElementById('app-screen').style.display = 'none';
    document.getElementById('login-screen').style.display = 'flex';
    document.getElementById('login-user').value = '';
    document.getElementById('login-pass').value = '';
    document.getElementById('login-error').style.display = 'none';
});

// =============================================
//  AUTO-LOGIN si ya hay sesión
// =============================================
window.addEventListener('DOMContentLoaded', function () {
    const logged = localStorage.getItem('logged_user');
    if (logged && USERS[logged]) {
        document.getElementById('login-screen').style.display = 'none';
        document.getElementById('app-screen').style.display = 'block';
        initApp();
    }
});

// =============================================
//  TODO LIST (lógica original, adaptada)
// =============================================
let activityCount = 0;
let pendingCount  = 0;
let filter_value  = 'todos';

function initApp() {
    activityCount = parseInt(localStorage.getItem('total_count'))   || 0;
    pendingCount  = parseInt(localStorage.getItem('pending_count')) || 0;
    filter_value  = localStorage.getItem('filtro') || 'todos';

    actualizarFiltro();
    document.getElementById('counter').textContent = 'Tareas pendientes: ' + pendingCount;

    if (activityCount > 0) {
        reloadActivities();
    } else {
        localStorage.setItem('total_count',   0);
        localStorage.setItem('pending_count', 0);
        localStorage.setItem('filtro', 'todos');
    }
}

// Añadir tarea
document.getElementById('add').addEventListener('click', function (e) {
    e.preventDefault();
    const val = document.getElementById('actname').value.trim();
    if (val.length < 3) {
        alert('AVISO: La tarea debe tener al menos 3 caracteres.');
    } else {
        spawnActivity(val);
    }
});

function spawnActivity(act_name) {
    const actividad = { id: activityCount, name: act_name, estado: 'pendiente' };
    localStorage.setItem('activity' + activityCount, JSON.stringify(actividad));
    activityCount++;
    pendingCount++;
    localStorage.setItem('total_count',   activityCount);
    localStorage.setItem('pending_count', pendingCount);
    document.getElementById('counter').textContent = 'Tareas pendientes: ' + pendingCount;
    document.getElementById('actname').value = '';
    document.getElementById('show').innerHTML = '';
    reloadActivities();
}

function reloadActivities() {
    const container = document.getElementById('show');
    container.innerHTML = '';
    const total = parseInt(localStorage.getItem('total_count')) || 0;

    for (let index = 0; index < total; index++) {
        const activ = JSON.parse(localStorage.getItem('activity' + index));
        if (!activ) continue;
        if (filter_value !== 'todos' && activ.estado !== filter_value) continue;

        const li = document.createElement('li');
        li.id = 'hold' + index;

        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.id   = 'checkid' + index;
        checkbox.checked = activ.estado === 'completada';

        const label = document.createElement('label');
        label.textContent = activ.estado === 'completada' ? '✅ ' + activ.name : activ.name;
        label.htmlFor = 'checkid' + index;
        label.id = 'lablid' + index;

        // Doble clic para editar
        label.addEventListener('dblclick', function () {
            const input = document.createElement('input');
            input.type  = 'text';
            input.value = activ.name;
            input.id    = 'edit-' + index;
            label.replaceWith(input);
            input.focus();
            input.addEventListener('blur',    () => guardarEdicion(input, index));
            input.addEventListener('keydown', (e) => { if (e.key === 'Enter') guardarEdicion(input, index); });
        });

        li.appendChild(checkbox);
        li.appendChild(label);
        container.appendChild(li);
    }
}

// Cambiar estado (completada / pendiente)
document.addEventListener('change', function (e) {
    if (!e.target.matches('input[type="checkbox"]')) return;
    const id  = e.target.id.replace('checkid', '');
    const act = JSON.parse(localStorage.getItem('activity' + id));
    if (!act) return;

    const label = document.getElementById('lablid' + id);

    if (e.target.checked) {
        act.estado = 'completada';
        if (label) label.textContent = '✅ ' + act.name;
        pendingCount--;
    } else {
        act.estado = 'pendiente';
        if (label) label.textContent = act.name;
        pendingCount++;
    }

    localStorage.setItem('activity' + id, JSON.stringify(act));
    localStorage.setItem('pending_count', pendingCount);
    document.getElementById('counter').textContent = 'Tareas pendientes: ' + pendingCount;
});

// Eliminar seleccionadas
document.getElementById('delete').addEventListener('click', function (e) {
    e.preventDefault();
    const total   = parseInt(localStorage.getItem('total_count')) || 0;
    const tachadas = [];

    for (let i = 0; i < total; i++) {
        const cb = document.getElementById('checkid' + i);
        if (cb && cb.checked) tachadas.push(i);
    }

    tachadas.forEach(i => localStorage.removeItem('activity' + i));

    const nuevas = [];
    for (let i = 0; i < total; i++) {
        const a = localStorage.getItem('activity' + i);
        if (a) nuevas.push(JSON.parse(a));
    }

    // Recalcular pendingCount desde las tareas que quedan
    pendingCount = nuevas.filter(a => a.estado === 'pendiente').length;

    localStorage.clear();
    localStorage.setItem('logged_user', localStorage.getItem('logged_user') || '');
    nuevas.forEach((act, i) => {
        act.id = i;
        localStorage.setItem('activity' + i, JSON.stringify(act));
    });

    // Restaurar usuario (clear lo borró)
    const usr = document.getElementById('login-user') ? (localStorage.getItem('logged_user') || '') : '';

    activityCount = nuevas.length;
    localStorage.setItem('total_count',   activityCount);
    localStorage.setItem('pending_count', pendingCount);
    localStorage.setItem('filtro',        filter_value);

    document.getElementById('counter').textContent = 'Tareas pendientes: ' + pendingCount;
    document.getElementById('show').innerHTML = '';
    reloadActivities();
});

// Filtro
document.getElementById('filter').addEventListener('click', function (e) {
    e.preventDefault();
    switch (filter_value) {
        case 'todos':     filter_value = 'pendiente';  break;
        case 'pendiente': filter_value = 'completada'; break;
        default:          filter_value = 'todos';       break;
    }
    localStorage.setItem('filtro', filter_value);
    actualizarFiltro();
    document.getElementById('show').innerHTML = '';
    reloadActivities();
});

function actualizarFiltro() {
    const btn = document.getElementById('filter');
    switch (filter_value) {
        case 'todos':      btn.textContent = 'Filtro: Todos';      break;
        case 'pendiente':  btn.textContent = 'Filtro: Pendientes'; break;
        case 'completada': btn.textContent = 'Filtro: Completadas'; break;
    }
}

function guardarEdicion(input, index) {
    const nuevoNombre = input.value.trim();
    if (nuevoNombre.length < 1) {
        alert('El nombre no puede estar vacío.');
        return;
    }
    const act = JSON.parse(localStorage.getItem('activity' + index));
    act.name = nuevoNombre;
    localStorage.setItem('activity' + index, JSON.stringify(act));
    document.getElementById('show').innerHTML = '';
    reloadActivities();
}
