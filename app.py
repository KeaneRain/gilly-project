from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import sqlite3
import os
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)

DATABASE = 'commissions.db'

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    if not os.path.exists(DATABASE):
        db = get_db()
        db.executescript('''
            CREATE TABLE IF NOT EXISTS commissions (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                service TEXT NOT NULL,
                gcash_code TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        db.commit()
        db.close()

def generate_gcash_code():
    """Generate a unique GCash code"""
    return f"GC-{uuid.uuid4().hex[:8].upper()}"

# Initialize database on startup
init_db()

# Commission submission endpoint
@app.route('/api/commission', methods=['POST'])
def submit_commission():
    try:
        data = request.json
        
        # Validate input
        if not all([data.get('name'), data.get('email'), data.get('service')]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        commission_id = str(uuid.uuid4())
        gcash_code = generate_gcash_code()
        
        db = get_db()
        db.execute('''
            INSERT INTO commissions (id, name, email, service, gcash_code)
            VALUES (?, ?, ?, ?, ?)
        ''', (commission_id, data['name'], data['email'], data['service'], gcash_code))
        db.commit()
        db.close()
        
        return jsonify({
            'success': True,
            'message': 'Commission submitted successfully!',
            'commission_id': commission_id,
            'gcash_code': gcash_code
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Admin: Get all commissions
@app.route('/admin/commissions', methods=['GET'])
def get_commissions():
    db = get_db()
    commissions = db.execute('SELECT * FROM commissions ORDER BY created_at DESC').fetchall()
    db.close()
    
    return jsonify([dict(c) for c in commissions])

# Admin: Update commission status
@app.route('/admin/commission/<commission_id>', methods=['PUT'])
def update_commission(commission_id):
    try:
        data = request.json
        status = data.get('status')
        
        if status not in ['pending', 'completed', 'cancelled']:
            return jsonify({'error': 'Invalid status'}), 400
        
        db = get_db()
        db.execute('UPDATE commissions SET status = ? WHERE id = ?', (status, commission_id))
        db.commit()
        db.close()
        
        return jsonify({'success': True, 'message': 'Commission updated'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Admin: Delete commission
@app.route('/admin/commission/<commission_id>', methods=['DELETE'])
def delete_commission(commission_id):
    try:
        db = get_db()
        db.execute('DELETE FROM commissions WHERE id = ?', (commission_id,))
        db.commit()
        db.close()
        
        return jsonify({'success': True, 'message': 'Commission deleted'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Admin Dashboard
@app.route('/admin')
def admin_dashboard():
    try:
        return render_template('admin.html')
    except:
        # Fallback if template not found - serve inline HTML
        return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Commission Admin Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .status-badge {
            padding: 0.5rem 1rem;
            border-radius: 0.25rem;
            font-weight: 600;
            font-size: 0.875rem;
        }
        .status-pending {
            background-color: #fef08a;
            color: #854d0e;
        }
        .status-completed {
            background-color: #dcfce7;
            color: #166534;
        }
        .status-cancelled {
            background-color: #fee2e2;
            color: #991b1b;
        }
    </style>
</head>
<body class="bg-gray-100">
    <div class="min-h-screen py-12 px-4">
        <div class="max-w-6xl mx-auto">
            <h1 class="text-4xl font-bold text-gray-900 mb-8">Commission Dashboard</h1>
            
            <div class="bg-white rounded-lg shadow">
                <div class="overflow-x-auto">
                    <table class="w-full">
                        <thead>
                            <tr class="bg-gray-50 border-b">
                                <th class="px-6 py-3 text-left text-sm font-semibold text-gray-900">Name</th>
                                <th class="px-6 py-3 text-left text-sm font-semibold text-gray-900">Email</th>
                                <th class="px-6 py-3 text-left text-sm font-semibold text-gray-900">Service</th>
                                <th class="px-6 py-3 text-left text-sm font-semibold text-gray-900">GCash Code</th>
                                <th class="px-6 py-3 text-left text-sm font-semibold text-gray-900">Status</th>
                                <th class="px-6 py-3 text-left text-sm font-semibold text-gray-900">Date</th>
                                <th class="px-6 py-3 text-left text-sm font-semibold text-gray-900">Actions</th>
                            </tr>
                        </thead>
                        <tbody id="commissions-table" class="divide-y divide-gray-200">
                            <tr>
                                <td colspan="7" class="px-6 py-4 text-center text-gray-500">Loading...</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- Status Modal -->
    <div id="statusModal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div class="bg-white rounded-lg p-6 max-w-sm mx-4">
            <h3 class="text-lg font-semibold mb-4">Update Status</h3>
            <div class="space-y-3 mb-6">
                <label class="flex items-center">
                    <input type="radio" name="status" value="pending" class="mr-2"> Pending
                </label>
                <label class="flex items-center">
                    <input type="radio" name="status" value="completed" class="mr-2"> Completed
                </label>
                <label class="flex items-center">
                    <input type="radio" name="status" value="cancelled" class="mr-2"> Cancelled
                </label>
            </div>
            <div class="flex gap-3">
                <button id="cancelBtn" class="flex-1 px-4 py-2 bg-gray-300 text-gray-900 rounded hover:bg-gray-400">Cancel</button>
                <button id="updateBtn" class="flex-1 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">Update</button>
            </div>
        </div>
    </div>

    <script>
        let currentCommissionId = null;
        const API_URL = 'http://localhost:5000';

        async function loadCommissions() {
            try {
                const response = await fetch(`${API_URL}/admin/commissions`);
                const commissions = await response.json();
                renderTable(commissions);
            } catch (error) {
                console.error('Error loading commissions:', error);
                document.getElementById('commissions-table').innerHTML = 
                    '<tr><td colspan="7" class="px-6 py-4 text-center text-red-500">Error loading data</td></tr>';
            }
        }

        function renderTable(commissions) {
            const table = document.getElementById('commissions-table');
            
            if (commissions.length === 0) {
                table.innerHTML = '<tr><td colspan="7" class="px-6 py-4 text-center text-gray-500">No commissions yet</td></tr>';
                return;
            }

            table.innerHTML = commissions.map(c => `
                <tr>
                    <td class="px-6 py-4 text-sm text-gray-900">${c.name}</td>
                    <td class="px-6 py-4 text-sm text-gray-600">${c.email}</td>
                    <td class="px-6 py-4 text-sm text-gray-900 font-semibold">${c.service}</td>
                    <td class="px-6 py-4 text-sm font-mono bg-gray-50 rounded">${c.gcash_code}</td>
                    <td class="px-6 py-4 text-sm">
                        <span class="status-badge status-${c.status}">${c.status.charAt(0).toUpperCase() + c.status.slice(1)}</span>
                    </td>
                    <td class="px-6 py-4 text-sm text-gray-600">${new Date(c.created_at).toLocaleDateString()}</td>
                    <td class="px-6 py-4 text-sm space-x-2">
                        <button onclick="openStatusModal('${c.id}')" class="px-3 py-1 bg-yellow-500 text-white rounded hover:bg-yellow-600">Edit</button>
                        <button onclick="deleteCommission('${c.id}')" class="px-3 py-1 bg-red-500 text-white rounded hover:bg-red-600">Delete</button>
                    </td>
                </tr>
            `).join('');
        }

        function openStatusModal(commissionId) {
            currentCommissionId = commissionId;
            document.getElementById('statusModal').classList.remove('hidden');
        }

        function closeStatusModal() {
            document.getElementById('statusModal').classList.add('hidden');
            currentCommissionId = null;
        }

        async function updateStatus() {
            const selectedStatus = document.querySelector('input[name="status"]:checked').value;
            
            try {
                const response = await fetch(`${API_URL}/admin/commission/${currentCommissionId}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ status: selectedStatus })
                });
                
                if (response.ok) {
                    closeStatusModal();
                    loadCommissions();
                }
            } catch (error) {
                console.error('Error updating status:', error);
            }
        }

        async function deleteCommission(commissionId) {
            if (!confirm('Are you sure you want to delete this commission?')) return;
            
            try {
                const response = await fetch(`${API_URL}/admin/commission/${commissionId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    loadCommissions();
                }
            } catch (error) {
                console.error('Error deleting commission:', error);
            }
        }

        document.getElementById('cancelBtn').addEventListener('click', closeStatusModal);
        document.getElementById('updateBtn').addEventListener('click', updateStatus);

        // Load commissions on page load
        loadCommissions();
        setInterval(loadCommissions, 5000); // Refresh every 5 seconds
    </script>
</body>
</html>'''

# Health check
@app.route('/health')
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=10000)