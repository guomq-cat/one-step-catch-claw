# 📊 Analytics & Logging Guide

Enhanced web version with comprehensive visitor tracking, IP logging, operation logs, and statistical analysis.

## 🎯 New Features (v2.1)

### Visitor Tracking
- ✅ **Unique Visitor Identification** - Track by IP address
- ✅ **Browser Detection** - Identify browser type and version
- ✅ **OS Detection** - Detect operating system
- ✅ **Device Type** - Desktop/Mobile/Tablet detection
- ✅ **Visit Count** - Track repeat visits
- ✅ **First/Last Visit** - Timestamp tracking

### Page View Analytics
- ✅ **Page Views** - Track all page accesses
- ✅ **Referrer Tracking** - Know where visitors came from
- ✅ **Timestamp Logging** - When pages were viewed
- ✅ **Hourly Traffic** - Traffic patterns by hour
- ✅ **Daily Traffic** - Traffic trends over days

### Operation Logs
- ✅ **All Actions Logged** - Every API call tracked
- ✅ **Status Tracking** - Success/failure recording
- ✅ **Duration Measurement** - How long operations take
- ✅ **Details Storage** - JSON-encoded operation details
- ✅ **IP Correlation** - Link operations to visitors

### Deployment Tracking
- ✅ **Deployment History** - Complete record of all deployments
- ✅ **Progress Tracking** - Steps completed vs total
- ✅ **Error Recording** - Capture failure reasons
- ✅ **Timing Metrics** - Start/end/completion times
- ✅ **Success Rate** - Calculate deployment success percentage

### Statistical Analysis
- ✅ **Real-time Statistics** - Live dashboard updates
- ✅ **Traffic Charts** - Visual representation of traffic
- ✅ **Browser Distribution** - Pie charts of browser usage
- ✅ **Device Analytics** - Desktop vs Mobile breakdown
- ✅ **Success Metrics** - Deployment success/failure rates

---

## 🚀 Quick Start

### Installation

```bash
# Install new dependencies
pip install -r requirements-web.txt

# Or manually install user-agents package
pip install user-agents==2.2.0
```

### Run Enhanced Version

```bash
# Run the analytics-enabled version
python3 web_deploy_analytics.py

# OR use quick launcher (create one)
chmod +x run-web-analytics.sh
./run-web-analytics.sh
```

### Access Points

| Interface | URL | Purpose |
|-----------|-----|---------|
| Main Deployment | http://localhost:5000 | Deploy OpenClaw |
| Admin Dashboard | http://localhost:5000/admin | View analytics |

---

## 📊 Admin Dashboard

### Overview Cards

The dashboard displays 6 key metrics:

1. **👥 Total Visitors** - All-time unique visitors
2. **👁️ Today's Visitors** - Visitors in last 24 hours
3. **📄 Total Page Views** - All page accesses
4. **🚀 Successful Deployments** - Completed deployments
5. **❌ Failed Deployments** - Failed attempts
6. **✅ Success Rate** - Percentage of successful deployments

### Traffic Charts

Four interactive charts show traffic patterns:

1. **Hourly Traffic (Last 24 Hours)**
   - Line chart showing visitor activity by hour
   - Helps identify peak usage times

2. **Daily Traffic (Last 7 Days)**
   - Bar chart showing daily visitor counts
   - Shows week-long trends

3. **Browser Distribution**
   - Doughnut chart of browser market share
   - Shows which browsers visitors use

4. **Device Types**
   - Pie chart of device categories
   - Desktop vs Mobile vs Tablet

### Data Tables

Three detailed tables show granular data:

#### Recent Visitors Table
- IP Address
- Browser
- Operating System
- Device Type
- Number of Visits
- Last Visit Time

#### Operation Logs Table
- Timestamp
- IP Address
- Operation Type (page_access, api_call, deployment, etc.)
- Operation Name
- Status (success/error/warning)
- Duration (milliseconds)

#### Deployment History Table
- Deployment ID
- IP Address
- Installation Directory
- Status (running/completed/failed)
- Progress (percentage bar)
- Started At timestamp
- Duration

---

## 🔧 Technical Implementation

### Database Schema

SQLite database (`analytics.db`) with 5 tables:

```sql
-- Visitors table
CREATE TABLE visitors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip_address TEXT NOT NULL,
    user_agent TEXT,
    browser TEXT,
    os TEXT,
    device_type TEXT,
    first_visit TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_visit TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    visit_count INTEGER DEFAULT 1
);

-- Page views table
CREATE TABLE page_views (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visitor_id INTEGER,
    ip_address TEXT,
    page_url TEXT,
    referrer TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (visitor_id) REFERENCES visitors(id)
);

-- Operation logs table
CREATE TABLE operation_logs (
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
);

-- Deployments table
CREATE TABLE deployments (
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
);

-- System metrics table
CREATE TABLE system_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metric_name TEXT NOT NULL,
    metric_value REAL,
    unit TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### API Endpoints

New analytics endpoints added:

```python
# Get comprehensive statistics
GET /api/analytics/stats

# Get recent operation logs
GET /api/analytics/logs?limit=100

# Get recent visitors
GET /api/analytics/visitors?limit=50

# Get deployment history
GET /api/analytics/deployments?limit=50

# Admin dashboard page
GET /admin
```

### Decorator for Tracking

Automatic visitor tracking using decorator:

```python
@app.route('/your-page')
@track_visitor  # Automatically tracks visitor and page view
def your_page():
    return render_template('your-page.html')
```

### Manual Operation Logging

Log specific operations:

```python
analytics_db.log_operation(
    visitor_id,
    ip_address,
    'operation_type',      # e.g., 'deployment', 'api_call'
    'Operation Name',      # e.g., 'Start Deployment'
    'success',             # status: success/error/warning
    {'key': 'value'},      # optional details (JSON)
    duration_ms            # optional duration in milliseconds
)
```

---

## 📈 Statistics Available

### Visitor Metrics

- `total_visitors` - All-time unique visitors
- `today_visitors` - Unique visitors in last 24h
- `recent_visitors_24h` - Recent visitor count
- `top_browsers` - Top 5 browsers by usage
- `device_types` - Device type breakdown

### Page View Metrics

- `total_page_views` - All-time page views
- `hourly_traffic` - Hourly breakdown (last 24h)
- `daily_traffic` - Daily breakdown (last 7d)

### Deployment Metrics

- `successful_deployments` - Completed deployments
- `failed_deployments` - Failed deployments
- `running_deployments` - Currently running
- `success_rate` - Success percentage
- `avg_deployment_time` - Average deployment duration

### Operation Metrics

- `recent_operations` - Operations in last 24h
- Operation type breakdown
- Status distribution

---

## 🎯 Use Cases

### For Administrators

1. **Monitor Usage**
   - See how many people are using the tool
   - Identify peak usage times
   - Track adoption over time

2. **Troubleshoot Issues**
   - Review failed deployments
   - Check operation logs for errors
   - Identify problematic configurations

3. **Optimize Performance**
   - Check average deployment times
   - Identify slow operations
   - Monitor resource usage

4. **Security Monitoring**
   - Track IP addresses
   - Monitor for unusual activity
   - Audit all operations

### For Developers

1. **Understand User Behavior**
   - See which features are used most
   - Track common configuration choices
   - Identify pain points

2. **Improve UX**
   - Analyze browser/device usage
   - Optimize for popular platforms
   - Fix browser-specific issues

3. **Test Features**
   - Monitor feature adoption
   - Track error rates
   - Gather usage statistics

---

## 🔒 Privacy & Security

### What's Tracked

- IP Address (anonymized in production)
- Browser type and version
- Operating system
- Device type
- Page URLs accessed
- Operations performed
- Deployment configurations

### Data Storage

- SQLite database on local filesystem
- No external data transmission
- GDPR-compliant (IP-based tracking only)
- Can be disabled if needed

### Recommended Practices

1. **For Production:**
   - Anonymize IP addresses (remove last octet)
   - Add cookie consent banner
   - Provide opt-out mechanism
   - Regular data purging

2. **For Development:**
   - Full IP tracking is fine
   - Keep all logs for debugging
   - No consent needed (internal use)

3. **Data Retention:**
   - Implement automatic cleanup
   - Keep recent data (e.g., 90 days)
   - Archive old deployment records

---

## 🛠️ Customization

### Change Data Retention

Edit database queries to limit historical data:

```python
# In get_statistics(), add WHERE clauses:
WHERE timestamp >= datetime('now', '-30 days')
```

### Add Custom Metrics

Add to `system_metrics` table:

```python
cursor.execute('''
    INSERT INTO system_metrics (metric_name, metric_value, unit)
    VALUES (?, ?, ?)
''', ('cpu_usage', 45.2, 'percent'))
```

### Export Data

Create export endpoint:

```python
@app.route('/api/analytics/export')
def export_data():
    stats = analytics_db.get_statistics()
    return jsonify(stats)
```

### Real-time Updates

Dashboard auto-refreshes every 30 seconds. Change interval:

```javascript
// In admin.js
statsUpdateInterval = setInterval(() => {
    loadStatistics();
    // ... other loads
}, 30000);  // Change to desired milliseconds
```

---

## 📊 Sample Data

### Example Visitor Record

```json
{
  "id": 1,
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "browser": "Chrome 120",
  "os": "macOS 14",
  "device_type": "Desktop",
  "first_visit": "2024-01-15 10:30:00",
  "last_visit": "2024-01-15 14:45:00",
  "visit_count": 5
}
```

### Example Operation Log

```json
{
  "id": 42,
  "visitor_id": 1,
  "ip_address": "192.168.1.100",
  "operation_type": "deployment",
  "operation_name": "Start Deployment",
  "status": "success",
  "details": {
    "install_dir": "/Users/user/openclaw",
    "config": {
      "log_level": "INFO",
      "max_workers": 4
    }
  },
  "duration_ms": 1250,
  "timestamp": "2024-01-15 14:30:00"
}
```

### Example Statistics

```json
{
  "total_visitors": 150,
  "today_visitors": 23,
  "total_page_views": 450,
  "successful_deployments": 89,
  "failed_deployments": 5,
  "success_rate": 94.68,
  "avg_deployment_time": 3.5,
  "top_browsers": [
    {"browser": "Chrome", "count": 80},
    {"browser": "Safari", "count": 40},
    {"browser": "Firefox", "count": 30}
  ],
  "device_types": [
    {"device_type": "Desktop", "count": 120},
    {"device_type": "Mobile", "count": 30}
  ]
}
```

---

## 🐛 Troubleshooting

### Database Not Created

```bash
# Check file permissions
ls -la analytics.db

# If missing, restart server (auto-creates on startup)
python3 web_deploy_analytics.py
```

### Stats Not Showing

```bash
# Check if database has data
sqlite3 analytics.db "SELECT COUNT(*) FROM visitors;"

# Should return number > 0
```

### Charts Not Rendering

1. Check Chart.js loaded (browser console)
2. Verify canvas elements exist
3. Check for JavaScript errors

### High Memory Usage

If database grows too large:

```sql
-- Clean old data
DELETE FROM page_views 
WHERE timestamp < datetime('now', '-90 days');

-- Vacuum database
VACUUM;
```

---

## 📝 Best Practices

### Performance

1. **Index Frequently Queried Columns:**
   ```sql
   CREATE INDEX idx_timestamp ON page_views(timestamp);
   CREATE INDEX idx_ip ON visitors(ip_address);
   ```

2. **Limit Query Results:**
   Always use LIMIT for large tables

3. **Regular Maintenance:**
   Schedule periodic cleanup jobs

### Privacy

1. **Anonymize IPs:**
   ```python
   ip_anon = '.'.join(ip.split('.')[:-1]) + '.0'
   ```

2. **Add Consent:**
   Implement cookie consent banner

3. **Provide Opt-Out:**
   Allow users to disable tracking

### Security

1. **Protect Admin Route:**
   Add authentication middleware

2. **Rate Limit:**
   Prevent abuse with rate limiting

3. **Audit Logs:**
   Regular review of operation logs

---

## 🎉 Summary

You now have enterprise-grade analytics and logging:

✅ **Complete Visitor Tracking**
✅ **Detailed Operation Logs**
✅ **Deployment History**
✅ **Real-time Statistics**
✅ **Visual Dashboards**
✅ **Chart.js Integration**
✅ **Auto-refresh Data**
✅ **SQLite Storage**

**Access Your Dashboard:**
- Main: http://localhost:5000
- Admin: http://localhost:5000/admin

**Monitor everything in real-time!** 📊🚀
