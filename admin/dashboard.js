const API_BASE = "http://localhost:8000";

async function fetchStats() {
    try {
        const response = await fetch(`${API_BASE}/admin/stats`);
        const data = await response.json();
        document.getElementById('totalUsers').innerText = data.total_users;
        document.getElementById('totalTerritories').innerText = data.total_territories;
        document.getElementById('totalArea').innerText = Math.round(data.total_area_captured).toLocaleString();
    } catch (error) {
        console.error("Error fetching stats:", error);
    }
}

async function fetchUsers() {
    try {
        const response = await fetch(`${API_BASE}/admin/users`);
        const users = await response.json();
        const tbody = document.getElementById('userTableBody');
        tbody.innerHTML = '';

        users.forEach(user => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${user.username}</td>
                <td>${user.email}</td>
                <td>
                    <span class="status-badge ${user.is_active ? 'status-active' : 'status-banned'}">
                        ${user.is_active ? 'Active' : 'Banned'}
                    </span>
                </td>
                <td>
                    <button class="${user.is_active ? 'btn-danger' : ''}" onclick="toggleStatus('${user.id}')">
                        ${user.is_active ? 'Ban' : 'Unban'}
                    </button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error("Error fetching users:", error);
    }
}

async function toggleStatus(userId) {
    try {
        const response = await fetch(`${API_BASE}/admin/users/${userId}/toggle-status`, {
            method: 'POST'
        });
        if (response.ok) {
            fetchUsers();
            fetchStats();
        }
    } catch (error) {
        console.error("Error toggling status:", error);
    }
}

// Initial load
fetchStats();
fetchUsers();

// Refresh every 30s
setInterval(() => {
    fetchStats();
    fetchUsers();
}, 30000);
