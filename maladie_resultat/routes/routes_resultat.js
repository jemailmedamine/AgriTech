const express = require("express");
const router = express.Router();
const Resultat = require("../models/Resultat");

// Middleware pour tester existence par ID
async function checkResultatExists(req, res, next) {
    const { id } = req.params;
    const resultat = await Resultat.findById(id);
    if (!resultat) {
        return res.status(404).json({ message: "Resultat non trouvé" });
    }
    req.resultat = resultat;
    next();
}

// CREATE
router.post("/", async (req, res) => {
    try {
        const resultat = await Resultat.create(req.body);
        res.status(201).json(resultat);
    } catch (err) {
        res.status(400).json(err);
    }
});

// READ ALL
router.get("/", async (req, res) => {
    try {
        const resultats = await Resultat.find();
        res.json(resultats);
    } catch (err) {
        res.status(500).json(err);
    }
});

// READ BY ID
router.get("/:id", checkResultatExists, (req, res) => {
    res.json(req.resultat);
});





// GET /resultats/terrain/:idTerrain/future
router.get("/terrain/:idTerrain/future", async (req, res) => {
    try {
        const idTerrain = Number(req.params.idTerrain);

        const today = new Date();
        today.setHours(0, 0, 0, 0);

        const resultats = await Resultat.find({
            idTerrain: idTerrain,
            jour: { $gt: today }
        }).sort({ jour: 1 });

        res.json(resultats);
    } catch (err) {
        res.status(500).json(err);
    }
});



// UPDATE
router.put("/:id", checkResultatExists, async (req, res) => {
    try {
        Object.assign(req.resultat, req.body);
        await req.resultat.save();
        res.json(req.resultat);
    } catch (err) {
        res.status(400).json(err);
    }
});

// DELETE
router.delete("/:id", checkResultatExists, async (req, res) => {
    try {
        await req.resultat.remove();
        res.json({ message: "Resultat supprimé" });
    } catch (err) {
        res.status(500).json(err);
    }
});

module.exports = router;
