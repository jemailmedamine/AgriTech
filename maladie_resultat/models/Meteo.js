const mongoose = require("mongoose");

const meteoSchema = new mongoose.Schema({
    temperature_2m_c: {
        type: Number,
        required: true
    },
    precipitation_mm: {
        type: Number,
        required: true
    },
    wind_speed_10m_m_s: {
        type: Number,
        required: true
    },
    relative_humidity_2m_pct: {
        type: Number,
        required: true
    },
    date_H: {
        type: Date,
        required: true
    },

    idTerrain: {
        type: Number,
        required: true
    },


}, { timestamps: true });

module.exports = mongoose.model("Meteo", meteoSchema);
