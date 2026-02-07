const mongoose = require("mongoose");

const resultatSchema = new mongoose.Schema({
    maladie: {
        type: String,
        required: true,
        maxlength: 15
    },
    description: {
        type: String,
        required: true
    },
    jour: {
        type: Date,
        required: true
    },

    idTerrain: {
        type: Number,
        required: true
    },

}, { timestamps: true });

module.exports = mongoose.model("Resultat", resultatSchema);
