import { initMongoDB } from '../src/db/initMongoDB.js';
import {
  Region,
  District,
  Community,
  Settlement,
  CityDistrict,
} from '../src/db/models/index.js';

const checkImport = async () => {
  try {
    await initMongoDB();

    console.log('Checking imported data...\n');

    const regionsCount = await Region.countDocuments();
    const districtsCount = await District.countDocuments();
    const communitiesCount = await Community.countDocuments();
    const settlementsCount = await Settlement.countDocuments();
    const cityDistrictsCount = await CityDistrict.countDocuments();

    console.log('='.repeat(50));
    console.log('Collection Counts:');
    console.log('='.repeat(50));
    console.log(`Regions: ${regionsCount} (expected: ~27)`);
    console.log(`Districts: ${districtsCount} (expected: ~500-700)`);
    console.log(`Communities: ${communitiesCount} (expected: ~1,500-2,000)`);
    console.log(`Settlements: ${settlementsCount} (expected: ~28,000-29,000)`);
    console.log(`City Districts: ${cityDistrictsCount} (expected: ~200-500)`);
    console.log('='.repeat(50));

    // Check sample documents
    const sampleRegion = await Region.findOne();
    const sampleSettlement = await Settlement.findOne().populate(
      'region district community',
    );

    console.log('\nSample Region:');
    console.log(sampleRegion);

    console.log('\nSample Settlement:');
    console.log(sampleSettlement);

    // Verify relationships
    const settlementsWithLocation = await Settlement.countDocuments({
      location: { $exists: true },
    });

    console.log(
      `\nSettlements with geographic coordinates: ${settlementsWithLocation}`,
    );
    console.log('(Note: Coordinates are not imported by default script)');

    process.exit(0);
  } catch (error) {
    console.error('Error checking import:', error);
    process.exit(1);
  }
};

checkImport();
