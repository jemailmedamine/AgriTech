const express = require("express");
const router = express.Router();
const Meteo = require("../models/Meteo");

// Middleware pour tester existence par ID
async function checkMeteoExists(req, res, next) {
    const { id } = req.params;
    const meteo = await Meteo.findById(id);
    if (!meteo) {
        return res.status(404).json({ message: "Meteo non trouvé" });
    }
    req.meteo = meteo; // passer le doc au prochain middleware
    next();
}

// CREATE
router.post("/", async (req, res) => {
    try {
        const meteo = await Meteo.create(req.body);
        res.status(201).json(meteo);
    } catch (err) {
        res.status(400).json(err);
    }
});

// READ ALL
router.get("/", async (req, res) => {
    try {
        const meteos = await Meteo.find();
        res.json(meteos);
    } catch (err) {
        res.status(500).json(err);
    }
});

// READ BY ID
router.get("/:id", checkMeteoExists, (req, res) => {
    res.json(req.meteo);
});

// UPDATE
router.put("/:id", checkMeteoExists, async (req, res) => {
    try {
        Object.assign(req.meteo, req.body);
        await req.meteo.save();
        res.json(req.meteo);
    } catch (err) {
        res.status(400).json(err);
    }
});

// DELETE
router.delete("/:id", checkMeteoExists, async (req, res) => {
    try {
        await req.meteo.remove();
        res.json({ message: "Meteo supprimé" });
    } catch (err) {
        res.status(500).json(err);
    }
});

module.exports = router;
