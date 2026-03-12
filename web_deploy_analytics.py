#!/usr/bin/env python3
"""
One-Step Catch Claw - Web-Based Interactive Deployment Tool
Enhanced with visitor tracking, IP logging, operation logs, and statistics.
"""

import os
import sys
import subprocess
import platform
import shutil
import json
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import stat
import sqlite3
from functools import wraps
import hashlib
import user_agents
from collections import defaultdict

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'one-step-catch-claw-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Database configuration
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'analytics.db')

# Global deployment state
deployment_state = {
    'in_progress': False,
    'current_step': None,
    'progress': 0,
    'logs': [],
    'success': False,
    'completed': False
}


class AnalyticsDB:
    """Database manager for analytics and logging"""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Visitors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS visitors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT NOT NULL,
                user_agent TEXT,
                browser TEXT,
                os TEXT,
                device_type TEXT,
                first_visit TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_visit TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                visit_count INTEGER DEFAULT 1
            )
        ''')
        
        # Page views table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS page_views (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                visitor_id INTEGER,
                ip_address TEXT,
                page_url TEXT,
                referrer TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (visitor_id) REFERENCES visitors(id)
            )
        ''')
        
        # Operation logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS operation_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                visitor_id INTEGER,
                ip_address TEXT,
                operation_type TEXT NOT NULL,
                operation_name TEXT,
                status TEXT,
                details TEXT,
                duration_ms INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (visitor_id) REFERENCES visitors(id)
            )
        ''')
        
        # Deployments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS deployments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                visitor_id INTEGER,
                ip_address TEXT,
                install_dir TEXT,
                config TEXT,
                status TEXT,
                steps_completed INTEGER,
                total_steps INTEGER,
                error_message TEXT,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                FOREIGN KEY (visitor_id) REFERENCES visitors(id)
            )
        ''')
        
        # System metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metric_name TEXT NOT NULL,
                metric_value REAL,
                unit TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def track_visitor(self, ip_address, user_agent):
        """Track visitor information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Parse user agent
        ua = user_agents.parse(user_agent) if user_agent else user_agents.parse("")
        browser = f"{ua.browser.family} {ua.browser.version.major}" if ua.browser.family else "Unknown"
        os_info = f"{ua.os.family} {ua.os.version.major}" if ua.os.family else "Unknown"
        device_type = ua.device.family or "Desktop"
        
        # Check if visitor exists
        cursor.execute('SELECT id, visit_count FROM visitors WHERE ip_address = ?', (ip_address,))
        visitor = cursor.fetchone()
        
        if visitor:
            # Update existing visitor
            cursor.execute('''
                UPDATE visitors 
                SET last_visit = CURRENT_TIMESTAMP, 
                    visit_count = visit_count + 1,
                    browser = ?,
                    os = ?,
                    device_type = ?
                WHERE id = ?
            ''', (browser, os_info, device_type, visitor['id']))
            visitor_id = visitor['id']
        else:
            # Insert new visitor
            cursor.execute('''
                INSERT INTO visitors (ip_address, user_agent, browser, os, device_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (ip_address, user_agent, browser, os_info, device_type))
            visitor_id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return visitor_id
    
    def log_page_view(self, visitor_id, ip_address, page_url, referrer=None):
        """Log page view"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO page_views (visitor_id, ip_address, page_url, referrer)
            VALUES (?, ?, ?, ?)
        ''', (visitor_id, ip_address, page_url, referrer))
        
        conn.commit()
        conn.close()
    
    def log_operation(self, visitor_id, ip_address, operation_type, operation_name, 
                     status, details=None, duration_ms=None):
        """Log operation"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO operation_logs 
            (visitor_id, ip_address, operation_type, operation_name, status, details, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (visitor_id, ip_address, operation_type, operation_name, status, 
              json.dumps(details) if details else None, duration_ms))
        
        conn.commit()
        conn.close()
    
    def log_deployment(self, visitor_id, ip_address, install_dir, config, status,
                      steps_completed=0, total_steps=8, error_message=None):
        """Log deployment"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if status == 'started':
            cursor.execute('''
                INSERT INTO deployments 
                (visitor_id, ip_address, install_dir, config, status, steps_completed, 
                 total_steps, started_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (visitor_id, ip_address, install_dir, json.dumps(config), status,
                  steps_completed, total_steps))
            deployment_id = cursor.lastrowid
        else:
            cursor.execute('''
                UPDATE deployments 
                SET status = ?, 
                    steps_completed = ?,
                    completed_at = CASE WHEN ? IN ('completed', 'failed') 
                                       THEN CURRENT_TIMESTAMP ELSE completed_at END,
                    error_message = ?
                WHERE visitor_id = ? AND status = 'running'
                ORDER BY id DESC LIMIT 1
            ''', (status, steps_completed, status, error_message, visitor_id))
            deployment_id = None
        
        conn.commit()
        conn.close()
        return deployment_id
    
    def get_statistics(self):
        """Get comprehensive statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Total visitors
        cursor.execute('SELECT COUNT(*) as count FROM visitors')
        stats['total_visitors'] = cursor.fetchone()['count']
        
        # Today's visitors
        cursor.execute('''
            SELECT COUNT(DISTINCT visitor_id) as count 
            FROM page_views 
            WHERE DATE(timestamp) = DATE('now')
        ''')
        stats['today_visitors'] = cursor.fetchone()['count']
        
        # Total page views
        cursor.execute('SELECT COUNT(*) as count FROM page_views')
        stats['total_page_views'] = cursor.fetchone()['count']
        
        # Total deployments
        cursor.execute("SELECT COUNT(*) as count FROM deployments WHERE status = 'completed'")
        stats['successful_deployments'] = cursor.fetchone()['count']
        
        # Failed deployments
        cursor.execute("SELECT COUNT(*) as count FROM deployments WHERE status = 'failed'")
        stats['failed_deployments'] = cursor.fetchone()['count']
        
        # Running deployments
        cursor.execute("SELECT COUNT(*) as count FROM deployments WHERE status = 'running'")
        stats['running_deployments'] = cursor.fetchone()['count']
        
        # Success rate
        total = stats['successful_deployments'] + stats['failed_deployments']
        stats['success_rate'] = (stats['successful_deployments'] / total * 100) if total > 0 else 0
        
        # Recent visitors (last 24 hours)
        cursor.execute('''
            SELECT COUNT(DISTINCT visitor_id) as count 
            FROM page_views 
            WHERE timestamp >= datetime('now', '-1 day')
        ''')
        stats['recent_visitors_24h'] = cursor.fetchone()['count']
        
        # Top browsers
        cursor.execute('''
            SELECT browser, COUNT(*) as count 
            FROM visitors 
            GROUP BY browser 
            ORDER BY count DESC 
            LIMIT 5
        ''')
        stats['top_browsers'] = [dict(row) for row in cursor.fetchall()]
        
        # Device types
        cursor.execute('''
            SELECT device_type, COUNT(*) as count 
            FROM visitors 
            GROUP BY device_type 
            ORDER BY count DESC
        ''')
        stats['device_types'] = [dict(row) for row in cursor.fetchall()]
        
        # Hourly traffic (last 24 hours)
        cursor.execute('''
            SELECT strftime('%H', timestamp) as hour, COUNT(*) as count 
            FROM page_views 
            WHERE timestamp >= datetime('now', '-1 day')
            GROUP BY hour 
            ORDER BY hour
        ''')
        stats['hourly_traffic'] = [dict(row) for row in cursor.fetchall()]
        
        # Daily traffic (last 7 days)
        cursor.execute('''
            SELECT DATE(timestamp) as date, COUNT(DISTINCT visitor_id) as count 
            FROM page_views 
            WHERE timestamp >= datetime('now', '-7 days')
            GROUP BY date 
            ORDER BY date
        ''')
        stats['daily_traffic'] = [dict(row) for row in cursor.fetchall()]
        
        # Recent operations
        cursor.execute('''
            SELECT operation_type, status, COUNT(*) as count 
            FROM operation_logs 
            WHERE timestamp >= datetime('now', '-1 day')
            GROUP BY operation_type, status
        ''')
        stats['recent_operations'] = [dict(row) for row in cursor.fetchall()]
        
        # Average deployment time
        cursor.execute('''
            SELECT AVG(
                (julianday(completed_at) - julianday(started_at)) * 24 * 60
            ) as avg_minutes
            FROM deployments 
            WHERE status = 'completed' AND completed_at IS NOT NULL
        ''')
        result = cursor.fetchone()
        stats['avg_deployment_time'] = round(result['avg_minutes'], 2) if result['avg_minutes'] else 0
        
        conn.close()
        return stats
    
    def get_recent_logs(self, limit=100):
        """Get recent operation logs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT o.*, v.browser, v.os 
            FROM operation_logs o
            LEFT JOIN visitors v ON o.visitor_id = v.id
            ORDER BY o.timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        logs = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return logs
    
    def get_recent_visitors(self, limit=50):
        """Get recent visitors"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM visitors 
            ORDER BY last_visit DESC 
            LIMIT ?
        ''', (limit,))
        
        visitors = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return visitors
    
    def get_deployments(self, limit=50):
        """Get recent deployments"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT d.*, v.browser, v.os 
            FROM deployments d
            LEFT JOIN visitors v ON d.visitor_id = v.id
            ORDER BY d.started_at DESC 
            LIMIT ?
        ''', (limit,))
        
        deployments = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return deployments


# Initialize analytics database
analytics_db = AnalyticsDB(DB_PATH)


def track_visitor(f):
    """Decorator to track visitors and page views"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        ip_address = get_client_ip()
        user_agent = request.headers.get('User-Agent')
        
        # Track visitor
        visitor_id = analytics_db.track_visitor(ip_address, user_agent)
        
        # Log page view
        page_url = request.path
        referrer = request.headers.get('Referer')
        analytics_db.log_page_view(visitor_id, ip_address, page_url, referrer)
        
        # Store visitor_id in request context
        request.visitor_id = visitor_id
        request.ip_address = ip_address
        
        return f(*args, **kwargs)
    return decorated_function


def get_client_ip():
    """Get client IP address (handles proxies)"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr


@app.route('/')
@track_visitor
def index():
    """Serve the main page"""
    # Log operation
    analytics_db.log_operation(
        request.visitor_id,
        request.ip_address,
        'page_access',
        'Home Page',
        'success'
    )
    return render_template('index.html')


@app.route('/api/system-info')
@track_visitor
def get_system_info():
    """Get system information"""
    analytics_db.log_operation(
        request.visitor_id,
        request.ip_address,
        'api_call',
        'System Info',
        'success'
    )
    return jsonify(deployer.system_info)


@app.route('/api/check-requirements')
@track_visitor
def check_requirements():
    """Check system requirements"""
    start_time = time.time()
    
    results = {
        'python': deployer.check_python(),
        'pip': deployer.check_pip(),
        'git': deployer.check_git()
    }
    
    duration_ms = int((time.time() - start_time) * 1000)
    
    # Log operation
    analytics_db.log_operation(
        request.visitor_id,
        request.ip_address,
        'system_check',
        'Requirements Check',
        'success',
        results,
        duration_ms
    )
    
    return jsonify(results)


@app.route('/api/deploy', methods=['POST'])
@track_visitor
def start_deployment():
    """Start deployment process"""
    global deployment_state
    
    if deployment_state['in_progress']:
        analytics_db.log_operation(
            request.visitor_id,
            request.ip_address,
            'deployment',
            'Start Deployment',
            'failed',
            {'error': 'Deployment already in progress'}
        )
        return jsonify({'error': 'Deployment already in progress'}), 400
    
    data = request.json
    install_dir = data.get('install_dir', os.path.join(os.path.expanduser("~"), "openclaw"))
    config = data.get('config', {})
    
    # Log deployment start
    analytics_db.log_deployment(
        request.visitor_id,
        request.ip_address,
        install_dir,
        config,
        'started'
    )
    
    analytics_db.log_operation(
        request.visitor_id,
        request.ip_address,
        'deployment',
        'Start Deployment',
        'started',
        {'install_dir': install_dir, 'config': config}
    )
    
    # Reset state
    deployment_state = {
        'in_progress': False,
        'current_step': None,
        'progress': 0,
        'logs': [],
        'success': False,
        'completed': False
    }
    
    # Start deployment in background thread
    thread = threading.Thread(target=deployer.deploy, args=(install_dir, config))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'Deployment started', 'status': 'running'})


@app.route('/api/status')
def get_status():
    """Get current deployment status"""
    global deployment_state
    return jsonify(deployment_state)


@app.route('/api/reset')
@track_visitor
def reset_status():
    """Reset deployment status"""
    global deployment_state
    deployment_state = {
        'in_progress': False,
        'current_step': None,
        'progress': 0,
        'logs': [],
        'success': False,
        'completed': False
    }
    
    analytics_db.log_operation(
        request.visitor_id,
        request.ip_address,
        'deployment',
        'Reset Status',
        'success'
    )
    
    return jsonify({'message': 'Status reset'})


@app.route('/api/analytics/stats')
@track_visitor
def get_analytics_stats():
    """Get analytics statistics"""
    stats = analytics_db.get_statistics()
    
    analytics_db.log_operation(
        request.visitor_id,
        request.ip_address,
        'analytics',
        'Get Statistics',
        'success'
    )
    
    return jsonify(stats)


@app.route('/api/analytics/logs')
@track_visitor
def get_operation_logs():
    """Get operation logs"""
    limit = request.args.get('limit', 100, type=int)
    logs = analytics_db.get_recent_logs(limit)
    
    return jsonify(logs)


@app.route('/api/analytics/visitors')
@track_visitor
def get_visitors():
    """Get recent visitors"""
    limit = request.args.get('limit', 50, type=int)
    visitors = analytics_db.get_recent_visitors(limit)
    
    return jsonify(visitors)


@app.route('/api/analytics/deployments')
@track_visitor
def get_deployments():
    """Get deployment history"""
    limit = request.args.get('limit', 50, type=int)
    deployments = analytics_db.get_deployments(limit)
    
    return jsonify(deployments)


@app.route('/admin')
@track_visitor
def admin_dashboard():
    """Admin dashboard for analytics"""
    return render_template('admin.html')


@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    emit('connected', {'message': 'Connected to deployment server'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    pass


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("One-Step Catch Claw - Web Interface")
    print("Enhanced with Analytics & Logging")
    print("=" * 60)
    print("\nStarting web server...")
    print("Main Interface: http://localhost:5000")
    print("Admin Dashboard: http://localhost:5000/admin")
    print("\nPress Ctrl+C to stop the server\n")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
