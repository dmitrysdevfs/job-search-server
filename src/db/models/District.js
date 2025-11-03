import mongoose from 'mongoose';

const districtSchema = new mongoose.Schema(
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

districtSchema.index({ region: 1, code: 1 });

export const District = mongoose.model('District', districtSchema);



