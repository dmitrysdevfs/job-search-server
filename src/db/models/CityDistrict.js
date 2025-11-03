import mongoose from 'mongoose';

const cityDistrictSchema = new mongoose.Schema(
  {
    code: {
      type: String,
      required: true,
      unique: true,
      index: true,
    },
    name: {
      type: String,
      required: true,
    },
    settlement: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Settlement',
      required: true,
      index: true,
    },
    community: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Community',
      required: true,
      index: true,
    },
    district: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'District',
      required: true,
      index: true,
    },
    region: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Region',
      required: true,
      index: true,
    },
  },
  {
    timestamps: true,
  },
);

cityDistrictSchema.index({ settlement: 1, code: 1 });

export const CityDistrict = mongoose.model('CityDistrict', cityDistrictSchema);



