# Import Scripts

## Kodifikator Import

Script to import administrative-territorial units codifier from CSV to MongoDB Atlas.

### Prerequisites

1. **Install Python dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables** (same as for Node.js application):

   ```bash
   # Windows (PowerShell)
   $env:MONGODB_USER="your_user"
   $env:MONGODB_PASSWORD="your_password"
   $env:MONGODB_URL="your_cluster_url"
   $env:MONGODB_DB="your_database"

   # Windows (CMD)
   set MONGODB_USER=your_user
   set MONGODB_PASSWORD=your_password
   set MONGODB_URL=your_cluster_url
   set MONGODB_DB=your_database

   # Linux/Mac
   export MONGODB_USER=your_user
   export MONGODB_PASSWORD=your_password
   export MONGODB_URL=your_cluster_url
   export MONGODB_DB=your_database
   ```

    Or create `.env` file in project root (same as Node.js uses):

    ```MONGODB_USER=your_user
    MONGODB_PASSWORD=your_password
    MONGODB_URL=your_cluster_url
    MONGODB_DB=your_database
    ```

    The script will automatically load `.env` file if `python-dotenv` is installed (included in requirements.txt).

3. **Verify CSV file exists**:
   - Path: `temp/kodifikator.csv`
   - Should contain ~31,755 rows

### Running the Import

```bash
python scripts/import_kodifikator.py
```

### Expected Duration

- **Estimated time**: 30-90 seconds (depending on network latency and MongoDB Atlas tier)
- **Data volume**: ~31,755 rows from CSV
- **Collections created**: 5 (regions, districts, communities, settlements, citydistricts)
- **Actual document counts** (after import):
  - Regions: 27
  - Districts: 136
  - Communities: 1,772
  - Settlements: 29,702
  - City districts: 94

### Progress Monitoring

The script shows progress every 1000 rows with:

- Current row number
- Elapsed time
- Estimated remaining time

Example output:

```Reading CSV file: C:\Users\Admin\Projects\job-search-server\temp\kodifikator.csv
Starting import...

Processed 1000 rows... (5.2s, ~145.8s remaining)
Processed 2000 rows... (10.1s, ~138.9s remaining)
...
```

### What Gets Imported

- **Regions** (category O, K): Oblast, AR Crimea, special status cities
- **Districts** (category P): Rayons within regions
- **Communities** (category H): Territorial communities
- **Settlements** (category M, X, C): Cities, towns, villages
- **City Districts** (category B): Districts within large cities

### After Import

1. Verify collections in MongoDB Atlas:

   ```javascript
   // In MongoDB shell or Compass
   db.regions.countDocuments()
   db.districts.countDocuments()
   db.communities.countDocuments()
   db.settlements.countDocuments()
   db.citydistricts.countDocuments()
   ```

2. **Geographic coordinates**: Not imported by this script. To add coordinates:
   - Use geocoding API (Nominatim, Google Geocoding, etc.)
   - Update `settlement.location` field with GeoJSON Point format
   - See `docs/geospatial-queries-examples.md` for details

### Troubleshooting

#### **Error: pymongo is not installed**

```bash
pip install pymongo
```

#### **Error: Environment variables not set**

- Check that all 4 variables are set (MONGODB_USER, MONGODB_PASSWORD, MONGODB_URL, MONGODB_DB)

#### **Error: CSV file not found**

- Verify file exists at `temp/kodifikator.csv`
- Check file path is correct relative to project root

#### **Connection timeout**

- Check MongoDB Atlas IP whitelist (add your IP address)
- Verify connection string and credentials
- Check network connectivity

#### **Duplicate key errors**

- Script handles duplicates gracefully
- If re-running, existing documents will be skipped
- To re-import, drop collections first (careful!)
