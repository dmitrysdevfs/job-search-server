# Deployment Guide

## Render Deployment

### Prerequisites

1. MongoDB Atlas cluster with whitelisted IPs
2. Environment variables configured in Render dashboard
3. CSV data file available (for initial import)

### Environment Variables

Set these in Render dashboard (Environment tab):

```MONGODB_USER=your_user
MONGODB_PASSWORD=your_password
MONGODB_URL=your_cluster_url
MONGODB_DB=your_database
PORT=3001
```

### Initial Data Import

After deployment, import administrative-territorial units data:

#### Option 1: Using Render Shell

1. Go to Render Dashboard → Your Service → Shell
2. Run:

```bash
cd /opt/render/project/src
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python scripts/import_kodifikator.py
```

#### Option 2: Using Render CLI

```bash
render shell
cd /opt/render/project/src
python scripts/import_kodifikator.py
```

#### Option 3: Local Import (Before Deployment)

Run import script locally before deploying (recommended for large datasets):

```bash
python scripts/import_kodifikator.py
```

### Updating Data

When administrative-territorial units codifier is updated:

1. Download new CSV file
2. Upload to `temp/kodifikator.csv` (or use Render Shell to upload)
3. Run import script (it will only add missing records)

### CSV File Location

For Render deployment, you have options:

1. **Upload via Shell**: Upload CSV to `/opt/render/project/src/temp/`
2. **External Storage**: Store CSV in S3/Cloud Storage and download in script
3. **Pre-import**: Run import locally before first deployment

### Python Dependencies

Render will automatically install Python dependencies from `requirements.txt` if Python is detected.

To ensure Python is available in Render:

1. Add `runtime.txt` (optional):

   ```   python-3.12.6
   ```

2. Or configure in Render dashboard → Settings → Environment

### Troubleshooting

**Script not found**: Ensure scripts are committed to git repository

**CSV file not found**: Upload file to Render or use external storage

**Connection timeout**: Check MongoDB Atlas IP whitelist includes Render IPs

**Permission denied**: Ensure script has execute permissions
