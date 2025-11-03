import mongoose from 'mongoose';

const communitySchema = new mongoose.Schema(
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
    district: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'District',
      required: true,
      index: true,
    },
  },
  {
    timestamps: true,
  },
);

communitySchema.index({ region: 1, district: 1, code: 1 });

export const Community = mongoose.model('Community', communitySchema);



