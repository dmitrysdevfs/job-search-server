import mongoose from 'mongoose';

const settlementSchema = new mongoose.Schema(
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
    category: {
      type: String,
      enum: ['M', 'X', 'C'],
      required: true,
    },
    region: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Region',
      required: true,
      index: true,
    },
    district: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'District',
      required: true,
      index: true,
    },
    community: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Community',
      required: true,
      index: true,
    },
    hasCityDistricts: {
      type: Boolean,
      default: false,
    },
    location: {
      type: {
        type: String,
        enum: ['Point'],
        required: false,
      },
      coordinates: {
        type: [Number], // [longitude, latitude]
        required: false,
        validate: {
          validator: function (v) {
            return (
              !v ||
              (v.length === 2 &&
                v[0] >= -180 &&
                v[0] <= 180 &&
                v[1] >= -90 &&
                v[1] <= 90)
            );
          },
          message:
            'Coordinates must be [longitude, latitude] with valid ranges',
        },
      },
    },
  },
  {
    timestamps: true,
  },
);

settlementSchema.index({ region: 1, district: 1, community: 1, code: 1 });
settlementSchema.index({ category: 1 });

// Geospatial index for location queries
settlementSchema.index({ location: '2dsphere' });

export const Settlement = mongoose.model('Settlement', settlementSchema);
