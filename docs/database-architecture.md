# Database Architecture for Administrative-Territorial Units

## Overview

The database structure is designed to store administrative-territorial units codifier data with hierarchical relationships. This allows efficient queries and analysis of geographic data for unemployed persons and employers.

## Architecture Decision

**Separate collections for each hierarchical level** were chosen instead of a single collection with nested documents because:

1. **Normalization**: Avoids data duplication (region/district names repeat thousands of times)
2. **Query Performance**: Faster aggregations at different levels (e.g., count settlements per region)
3. **Referential Integrity**: Clear relationships between entities
4. **Scalability**: Better indexing strategy for large datasets
5. **Analytics**: Easier to perform cross-level analysis (migration patterns, employment statistics)

## Collections Structure

### 1. `regions` (First Level)

- **Category**: `O` (Region/AR Crimea) or `K` (City with special status: Kyiv, Sevastopol)
- **Purpose**: Top-level administrative units (27 total: 24 regions + 2 special cities + AR Crimea)
- **Schema**:
  - `code` (String, unique, indexed) - Official codifier code
  - `name` (String) - Region name
  - `category` (Enum: 'O', 'K')

### 2. `districts` (Second Level)

- **Category**: `P` (District in Region/AR Crimea)
- **Purpose**: Districts within regions
- **Schema**:
  - `code` (String, unique, indexed)
  - `name` (String)
  - `region` (ObjectId, ref: Region, indexed)

### 3. `communities` (Third Level)

- **Category**: `H` (Territorial community)
- **Purpose**: Territorial communities (amalgamated territorial communities)
- **Schema**:
  - `code` (String, unique, indexed)
  - `name` (String)
  - `region` (ObjectId, ref: Region, indexed)
  - `district` (ObjectId, ref: District, indexed)

**Note**: Community has references to both `region` and `district` for faster queries. While district already contains region reference, storing both allows direct region-to-community queries without joins.

### 4. `settlements` (Fourth Level)

- **Categories**: `M` (City), `X` (Settlement), `C` (Village)
- **Purpose**: Individual settlements (cities, towns, villages)
- **Schema**:
  - `code` (String, unique, indexed)
  - `name` (String)
  - `category` (Enum: 'M', 'X', 'C', indexed)
  - `region` (ObjectId, ref: Region, indexed)
  - `district` (ObjectId, ref: District, indexed)
  - `community` (ObjectId, ref: Community, indexed)
  - `hasCityDistricts` (Boolean) - Flag indicating if settlement has city districts
  - `location` (GeoJSON Point, optional) - Geographic coordinates `[longitude, latitude]` for settlement center

### 5. `citydistricts` (Additional Level)

- **Category**: `B` (City district)
- **Purpose**: Districts within large cities (only for cities that have them)
- **Schema**:
  - `code` (String, unique, indexed)
  - `name` (String)
  - `settlement` (ObjectId, ref: Settlement, indexed)
  - `community` (ObjectId, ref: Community, indexed)
  - `district` (ObjectId, ref: District, indexed)
  - `region` (ObjectId, ref: Region, indexed)

**Note**: CityDistrict stores references to all parent levels for efficient filtering and aggregation queries.

## Using References in Other Collections

When storing geographic data for unemployed persons or employers, use ObjectId references:

```javascript
// Example: Unemployed person schema
{
  registrationAddress: {
    settlement: ObjectId,  // Reference to Settlement
    cityDistrict: ObjectId,  // Optional, reference to CityDistrict
  },
  actualAddress: {
    settlement: ObjectId,
    cityDistrict: ObjectId,  // Optional
  }
}
```

## Benefits

1. **Data Integrity**: Single source of truth for administrative units
2. **Consistency**: Standardized naming and categorization
3. **Analytics**: Easy aggregation by region, district, community, or settlement
4. **Updates**: Changes to administrative structure only need updates in one place
5. **Query Flexibility**: Can query at any level of hierarchy

## Geospatial Support

Both `settlements` and `vacancies` collections support geospatial queries:

- **Settlement.location**: Optional GeoJSON Point for settlement center coordinates
- **Vacancy.location**: Required GeoJSON Point for exact work location

All geospatial fields use GeoJSON format:

```javascript
location: {
  type: "Point",
  coordinates: [longitude, latitude] // Note: longitude first!
}
```

Geospatial indexes (`2dsphere`) are automatically created for efficient radius-based queries.

**Example Use Cases**:

- Find all vacancies within 10 km of a candidate's location
- Find nearest candidates to a vacancy location
- Display settlements on a map
- Calculate travel distances

See `docs/geospatial-queries-examples.md` for detailed query examples.

## Indexes

All collections have indexes on:

- `code` field (unique index for fast lookups)
- Foreign key references (for join operations)
- Composite indexes on commonly queried combinations
- `2dsphere` geospatial index on `location` fields (for settlements and vacancies)

## Data Import

Use the Python script `scripts/import_kodifikator.py` to import data from CSV:

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export MONGODB_USER=your_user
export MONGODB_PASSWORD=your_password
export MONGODB_URL=your_cluster_url
export MONGODB_DB=your_database

# Run import
python scripts/import_kodifikator.py
```

The script handles:

- Parsing CSV with semicolon delimiter
- Creating hierarchical relationships
- Deduplication using code-based lookups
- Progress reporting
