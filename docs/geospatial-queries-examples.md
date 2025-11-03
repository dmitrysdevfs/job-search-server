# Geospatial Queries Examples

## Overview

MongoDB supports geospatial queries using GeoJSON format and `2dsphere` indexes. This document shows how to work with geodata for finding candidates within a radius.

## Data Structure

### Settlement with Optional Location

Settlements can optionally have coordinates (center point of the settlement):

```javascript
{
  code: "UA01020050010045207",
  name: "Бахчисарай",
  category: "M",
  location: {
    type: "Point",
    coordinates: [33.8571, 44.7528] // [longitude, latitude]
  },
  ...
}
```

### Vacancy with Required Location

Each vacancy must have exact coordinates:

```javascript
{
  title: "Software Developer",
  settlement: ObjectId("..."),
  location: {
    type: "Point",
    coordinates: [30.5234, 50.4501] // [longitude, latitude]
  },
  workLocationType: "office",
  isActive: true,
  ...
}
```

## Geospatial Index

Both models have `2dsphere` index on `location` field:

```javascript
settlementSchema.index({ location: '2dsphere' });
vacancySchema.index({ location: '2dsphere', isActive: 1 });
```

## Query Examples

### 1. Find Vacancies Within Radius (Kilometers)

```javascript
import { Vacancy } from './db/models/Vacancy.js';

// Find all active vacancies within 10 km of Kyiv center
const kyivCenter = {
  type: 'Point',
  coordinates: [30.5234, 50.4501], // [longitude, latitude]
};

const radiusInMeters = 10000; // 10 km = 10000 meters

const nearbyVacancies = await Vacancy.find({
  location: {
    $near: {
      $geometry: kyivCenter,
      $maxDistance: radiusInMeters,
    },
  },
  isActive: true,
}).populate('settlement employer');

console.log(`Found ${nearbyVacancies.length} vacancies within ${radiusInMeters / 1000} km`);
```

### 2. Find Vacancies Within Radius with Distance

```javascript
// Using aggregate pipeline to get distance in results
const nearbyVacanciesWithDistance = await Vacancy.aggregate([
  {
    $geoNear: {
      near: {
        type: 'Point',
        coordinates: [30.5234, 50.4501], // Kyiv
      },
      distanceField: 'distance', // Add distance field to results
      maxDistance: 10000, // 10 km in meters
      spherical: true,
      query: { isActive: true }, // Additional filters
    },
  },
  {
    $lookup: {
      from: 'settlements',
      localField: 'settlement',
      foreignField: '_id',
      as: 'settlementInfo',
    },
  },
  {
    $unwind: {
      path: '$settlementInfo',
      preserveNullAndEmptyArrays: true,
    },
  },
  {
    $project: {
      title: 1,
      description: 1,
      address: 1,
      distance: 1, // Distance in meters
      distanceKm: { $divide: ['$distance', 1000] }, // Distance in kilometers
      settlementName: '$settlementInfo.name',
      location: 1,
    },
  },
  {
    $sort: { distance: 1 }, // Sort by distance (nearest first)
  },
]);

// Result includes distance in meters and kilometers
// nearbyVacanciesWithDistance[0].distance - meters
// nearbyVacanciesWithDistance[0].distanceKm - kilometers
```

### 3. Find Candidates Within Radius of Vacancy Location

```javascript
import { Unemployed } from './db/models/Unemployed.js'; // Assuming this model exists

// Find candidates within 25 km of a vacancy
const vacancy = await Vacancy.findById(vacancyId);

if (!vacancy || !vacancy.location) {
  throw new Error('Vacancy not found or has no location');
}

const maxDistanceInMeters = 25000; // 25 km

const nearbyCandidates = await Unemployed.find({
  location: {
    $near: {
      $geometry: vacancy.location,
      $maxDistance: maxDistanceInMeters,
    },
  },
  status: 'available', // Example filter
}).populate('registrationAddress.settlement actualAddress.settlement');

console.log(`Found ${nearbyCandidates.length} candidates within 25 km`);
```

### 4. Find Settlements Within Radius

```javascript
import { Settlement } from './db/models/Settlement.js';

// Find all settlements within 50 km of a point
const centerPoint = {
  type: 'Point',
  coordinates: [30.5234, 50.4501], // Kyiv
};

const settlementsNearby = await Settlement.find({
  location: {
    $near: {
      $geometry: centerPoint,
      $maxDistance: 50000, // 50 km
    },
  },
}).populate('region district community');

// Count settlements by category
const settlementsByCategory = await Settlement.aggregate([
  {
    $geoNear: {
      near: centerPoint,
      distanceField: 'distance',
      maxDistance: 50000,
      spherical: true,
      query: { location: { $exists: true } },
    },
  },
  {
    $group: {
      _id: '$category',
      count: { $sum: 1 },
      avgDistance: { $avg: '$distance' },
    },
  },
]);

// Result: { _id: 'M', count: 15, avgDistance: 23456 }, ...
```

### 5. Find Vacancies Within Polygon (City Boundary)

```javascript
// Define polygon for city boundaries (example for Kyiv)
const cityBoundary = {
  type: 'Polygon',
  coordinates: [
    [
      [30.2345, 50.2123], // Point 1
      [30.7890, 50.2123], // Point 2
      [30.7890, 50.6789], // Point 3
      [30.2345, 50.6789], // Point 4
      [30.2345, 50.2123], // Close polygon
    ],
  ],
};

const vacanciesInCity = await Vacancy.find({
  location: {
    $geoWithin: {
      $geometry: cityBoundary,
    },
  },
  isActive: true,
});
```

### 6. Find All Vacancies Between Two Points (Bounding Box)

```javascript
// Southwest and Northeast corners
const boundingBox = {
  type: 'Polygon',
  coordinates: [
    [
      [30.0, 50.0], // Southwest
      [31.0, 50.0], // Southeast
      [31.0, 51.0], // Northeast
      [30.0, 51.0], // Northwest
      [30.0, 50.0], // Close polygon
    ],
  ],
};

const vacanciesInBox = await Vacancy.find({
  location: {
    $geoWithin: {
      $geometry: boundingBox,
    },
  },
  isActive: true,
});
```

## Helper Functions

### Convert Address to Coordinates

```javascript
// Example using a geocoding service (e.g., Nominatim, Google Geocoding API)
async function geocodeAddress(address) {
  // Implementation depends on your geocoding service
  // Returns { longitude, latitude }
  const response = await fetch(
    `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(address)}`,
  );
  const data = await response.json();
  if (data.length > 0) {
    return {
      type: 'Point',
      coordinates: [parseFloat(data[0].lon), parseFloat(data[0].lat)],
    };
  }
  return null;
}
```

### Update Settlement Location

```javascript
import { Settlement } from './db/models/Settlement.js';

async function updateSettlementLocation(settlementCode, coordinates) {
  const settlement = await Settlement.findOneAndUpdate(
    { code: settlementCode },
    {
      location: {
        type: 'Point',
        coordinates: coordinates, // [longitude, latitude]
      },
    },
    { new: true },
  );
  return settlement;
}
```

## Important Notes

1. **Coordinate Order**: MongoDB GeoJSON uses `[longitude, latitude]` order, not `[latitude, longitude]`!

2. **Distance Units**: All distances in MongoDB geospatial queries are in **meters**.

3. **2dsphere Index**: Required for all geospatial queries. Create it once:

   ```javascript
   await Settlement.createIndex({ location: '2dsphere' });
   await Vacancy.createIndex({ location: '2dsphere' });
   ```

4. **Performance**: Geospatial queries are very fast with proper indexes, even with millions of documents.

5. **Coordinate Precision**: Store coordinates with sufficient precision (at least 6-7 decimal places for meter-level accuracy).

6. **Missing Coordinates**: Documents without `location` field will be ignored by geospatial queries. Use `$exists: true` filter if needed.

## Migration Script Example

```javascript
// Script to add coordinates to existing settlements
import { Settlement } from './db/models/Settlement.js';
import { initMongoDB } from './db/initMongoDB.js';

async function migrateSettlementCoordinates() {
  await initMongoDB();

  const settlements = await Settlement.find({ location: { $exists: false } });

  for (const settlement of settlements) {
    // Geocode settlement name + region
    const settlementFullName = `${settlement.name}, Україна`;
    const coordinates = await geocodeAddress(settlementFullName);

    if (coordinates) {
      await Settlement.findByIdAndUpdate(settlement._id, {
        location: coordinates,
      });
      console.log(`Updated ${settlement.name}`);
    }
  }
}

migrateSettlementCoordinates();
```
