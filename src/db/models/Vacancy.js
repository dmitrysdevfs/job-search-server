import mongoose from 'mongoose';

const vacancySchema = new mongoose.Schema(
  {
    title: {
      type: String,
      required: true,
    },
    description: {
      type: String,
      required: true,
    },
    employer: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Employer',
      required: true,
      index: true,
    },
    // Administrative location (for filtering and display)
    settlement: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Settlement',
      required: false,
      index: true,
    },
    cityDistrict: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'CityDistrict',
      required: false,
    },
    address: {
      type: String,
      required: false,
    },
    // Exact geographic location for radius search
    location: {
      type: {
        type: String,
        enum: ['Point'],
        required: true,
      },
      coordinates: {
        type: [Number], // [longitude, latitude]
        required: true,
        validate: {
          validator: function (v) {
            return (
              v.length === 2 &&
              v[0] >= -180 &&
              v[0] <= 180 &&
              v[1] >= -90 &&
              v[1] <= 90
            );
          },
          message:
            'Coordinates must be [longitude, latitude] with valid ranges',
        },
      },
    },
    // Additional location details
    workLocationType: {
      type: String,
      enum: ['office', 'remote', 'hybrid', 'field'],
      required: true,
    },
    isActive: {
      type: Boolean,
      default: true,
      index: true,
    },
  },
  {
    timestamps: true,
  },
);

// Compound index for efficient geo queries with filters
vacancySchema.index({ location: '2dsphere', isActive: 1 });
vacancySchema.index({ settlement: 1, isActive: 1 });

export const Vacancy = mongoose.model('Vacancy', vacancySchema);



