import mongoose from 'mongoose';

const regionSchema = new mongoose.Schema(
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
      enum: ['O', 'K'],
      required: true,
    },
  },
  {
    timestamps: true,
  },
);

export const Region = mongoose.model('Region', regionSchema);



