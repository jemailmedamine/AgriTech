require('dotenv').config({ quiet: true })
const cors = require('cors');
const express = require('express')
const app = express()
const mongoose = require('mongoose')

mongoose.connect(process.env.DATABASE_URL)
const db = mongoose.connection
db.on('error', (error) => console.error(error))
db.once('open', () => console.log('Connected to Database'))
app.use(cors());
app.use(express.json())

const maladieRouter = require('./routes/routes_resultat')
app.use('/resultat', maladieRouter)

const meteoRouter = require('./routes/routes_meteo')
app.use('/meteo', meteoRouter)

app.listen(3000, () => console.log('Server Started')) 